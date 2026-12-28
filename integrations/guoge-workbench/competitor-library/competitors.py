"""本机竞品库。复用低粉爆款库的本地快照，只读、不发起外部搜索。"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import hits

HERE = Path(__file__).resolve().parent / '竞品库'
ASSETS = {
    '/competitors': ('index.html', 'text/html;charset=utf-8'),
    '/competitors/app.js': ('app.js', 'text/javascript;charset=utf-8'),
    '/competitors/ui.css': ('ui.css', 'text/css;charset=utf-8'),
}
CITY_WORDS = ('西安', '陕西', '咸阳', '渭南', '澄城', '白水', '宝鸡', '延安', '榆林')
MEDICAL_WORDS = ('医生', '医院', '医疗', '医美', '皮肤', '白癜风', '白斑', '健康', '门诊', '治疗', '复色', '照光')
DOCTOR_WORDS = ('医生', '主任', '院长', '博士', '专家', '医师', '教授', '大夫', '皮肤科', '医美咨询师')
DOCTOR_CONTENT_WORDS = ('医生说', '医生教', '医生提醒', '医生科普', '医生告诉', '专家说', '专家解读', '主任说', '主任提醒', '医学科普', '专业知识科普')
PATIENT_WORDS = ('患者的真实记录', '白癜风患者', '白斑患者', '白友', '治疗日常', '治疗记录', '复色', '抗白', '照光', '确诊', '复查', '白斑日记', '前后对比', '刚患', '陪孩子', '带孩子', '宝妈', '我的白斑', '我白癜风')
PATIENT_PRONOUNS = ('我', '我的', '本人', '孩子', '妈妈', '家人')
TREATMENT_WORDS = ('白癜风', '白斑', '治疗', '调理', '照光', '复色', '复查', '皮损', '忌口', '抗白')
DRAMA_WORDS = ('医疗短剧', '医学短剧', '医生短剧', '医院短剧', '健康短剧', '医美短剧', '情景剧', '小剧场', '剧情演绎', '角色扮演', '短剧')
DIGITAL_HUMAN_WORDS = ('数字人', 'AI数字人', '数字员工', '数字分身', '虚拟人', '虚拟主播', '数字主播', 'AI口播', '口播数字人', 'AI视频人', 'AI主播')
AI_ACQUISITION_WORDS = ('AI获客', 'AI获客视频', '数字获客', '获客系统', '私域引流', 'GEO')
AI_WORKFLOW_WORDS = ('AI工作流', 'AI 工作流', '工作流', '智能体', 'Agent', '提示词', '豆包', 'Claude', 'GPT', 'ChatGPT', '即梦', 'AI工具', 'FDE')
AESTHETIC_WORDS = ('医美', '美容院', '整形', '玻尿酸', '填充', '热玛吉', '光子嫩肤')
EDUCATION_WORDS = ('科普', '知识', '检查', '误区', '提醒', '解释', '指南')
STORE_WORDS = ('门店', '开业', '探店', '到店', '店里', '实体店', '店铺', '商家', '团购')

def text_of(row: dict[str, Any]) -> str:
    return ' '.join(str(row.get(k) or '') for k in ('title', 'author', 'cat', 'tags', 'source'))

def content_of(row: dict[str, Any]) -> str:
    return ' '.join(str(row.get(k) or '') for k in ('title', 'cat', 'tags', 'source'))

def has_any(text: str, words: tuple[str, ...]) -> bool:
    return any(word.lower() in text.lower() for word in words)

def work_missing(row: dict[str, Any]) -> list[str]:
    missing = []
    for key, label in (('url', '链接'), ('author', '作者'), ('date', '发布日期'), ('likes', '点赞')):
        if row.get(key) in (None, ''): missing.append(label)
    return missing

def classify_account(works: list[dict[str, Any]]) -> list[str]:
    text = ' '.join(text_of(x) for x in works)
    if any(word in text for word in CITY_WORDS): return ['同城竞品']
    if any(x.get('source') == '抖音对标 · 运营通' for x in works): return ['全国标杆']
    return ['待分类']

def topic_tags(works: list[dict[str, Any]]) -> list[str]:
    text = ' '.join(text_of(x) for x in works)
    content = ' '.join(content_of(x) for x in works)
    authors = ' '.join(str(x.get('author') or '') for x in works)
    medical = has_any(text, MEDICAL_WORDS)
    patient = medical and (has_any(content, PATIENT_WORDS) or (has_any(content, PATIENT_PRONOUNS) and has_any(content, TREATMENT_WORDS)))
    doctor = has_any(authors, DOCTOR_WORDS) or (has_any(content, DOCTOR_CONTENT_WORDS) and not patient)
    tags = []
    if doctor: tags.append('医生 IP')
    if patient: tags.append('患者案例' if doctor else '患者号')
    if medical and has_any(text, DRAMA_WORDS): tags.append('医疗短剧')
    if medical and has_any(text, AESTHETIC_WORDS): tags.append('医美咨询')
    if medical and has_any(text, EDUCATION_WORDS): tags.append('医疗科普')
    if medical and patient: tags.append('治疗记录')
    if has_any(text, DIGITAL_HUMAN_WORDS): tags.append('郭哥 AI 数字人')
    if has_any(text, AI_ACQUISITION_WORDS): tags.append('AI获客')
    if has_any(text, AI_WORKFLOW_WORDS): tags.append('AI工具与工作流')
    if has_any(text, STORE_WORDS): tags.append('门店活动')
    return tags or ['待分类']

def iso_max(values: list[str]) -> str:
    return max((x for x in values if x), default='')

def snapshot(kb: Path) -> dict[str, Any]:
    raw = hits.snapshot(kb)
    groups: dict[str, list[dict[str, Any]]] = {}
    for row in raw.get('rows', []):
        author = str(row.get('author') or '').strip() or '作者待核'
        groups.setdefault(author, []).append(row)
    accounts = []
    for author, works in sorted(groups.items(), key=lambda item: item[0]):
        safe_works, pending = [], 0
        for row in sorted(works, key=lambda x: (x.get('date') or '', x.get('stamp') or ''), reverse=True):
            missing = work_missing(row)
            if missing: pending += 1
            safe_works.append({
                'id': row.get('id'), 'url': row.get('url'), 'platform': row.get('platform'), 'title': row.get('title'),
                'category': row.get('cat'), 'kind': row.get('kind'), 'date': row.get('date'), 'captured_at': row.get('stamp'),
                'likes': row.get('likes'), 'fans': row.get('fans'), 'saves': row.get('saves'), 'comments': row.get('comments'),
                'tags': row.get('tags'), 'source': row.get('source'), 'missing': missing,
                'status': '待处理' if missing else '已采集待复核',
            })
        dates = [x['captured_at'] for x in safe_works if x.get('captured_at')]
        accounts.append({
            'key': re.sub(r'[^\w\u4e00-\u9fff-]+', '-', author).strip('-') or 'account',
            'nickname': author, 'platforms': sorted({x.get('platform') for x in safe_works if x.get('platform')}),
            'account_tags': classify_account(works), 'topic_tags': topic_tags(works), 'last_checked': iso_max(dates),
            'update_count': 0, 'pending_count': pending, 'status': '待处理' if pending else '已采集待复核',
            'source': '低粉爆款库本地快照', 'works': safe_works,
        })
    return {
        'schema': 'guoge-competitors/v1', 'source': 'hits.snapshot',
        'notice': '数据来自本地采集时快照。标签为规则初筛，账号标签和爆款原因仍需人工核验。',
        'stats': {
            'accounts': len(accounts), 'works': sum(len(x['works']) for x in accounts),
            'pending_accounts': sum(x['status'] == '待处理' for x in accounts), 'updated_accounts': 0,
            'hits': sum(1 for x in accounts for w in x['works'] if w.get('fans') is not None and w.get('likes') is not None and w['fans'] < 50000 and w['likes'] >= 500),
        }, 'accounts': accounts,
    }

def get(handler, kb: Path):
    if handler.path == '/competitors/data': return handler.reply(snapshot(kb))
    asset = ASSETS.get(handler.path)
    if not asset: return handler.send_error(404)
    data = (HERE / asset[0]).read_bytes()
    handler.send_response(200)
    handler.send_header('Content-Type', asset[1]); handler.send_header('Content-Length', str(len(data)))
    handler.send_header('Cache-Control', 'no-store'); handler.send_header('Referrer-Policy', 'no-referrer')
    handler.send_header('X-Content-Type-Options', 'nosniff')
    handler.send_header('Content-Security-Policy', "default-src 'none'; style-src 'self' 'unsafe-inline'; script-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
    handler.end_headers(); handler.wfile.write(data)
