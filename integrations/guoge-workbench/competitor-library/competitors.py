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
MEDICAL_WORDS = ('医生', '医院', '医疗', '医美', '皮肤', '白癜风', '健康', '门诊', '咨询师')
STORE_WORDS = ('门店', '开业', '活动', '探店', '到店', '店里', '同城')

def text_of(row: dict[str, Any]) -> str:
    return ' '.join(str(row.get(k) or '') for k in ('title', 'author', 'cat', 'tags', 'source'))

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
    tags = []
    if any(word in text for word in MEDICAL_WORDS): tags.append('医生 IP')
    if any(word in text for word in STORE_WORDS): tags.append('门店活动')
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
