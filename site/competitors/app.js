const STORE_KEY='gg-competitor-local-v3'
const SYNC_KEY='gg-competitor-sync-v1'
const DRAFT_KEY='gg-competitor-drafts-v1'
const state={source:[],accounts:[],status:'all',account:'all',topic:'all',query:'',discover:false,editingKey:null,selected:new Set(),notice:''}
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)]
const esc=s=>String(s??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const fmt=n=>n==null?'待核':Number(n).toLocaleString('zh-CN')
const initial=s=>String(s||'').slice(0,1)||'竞'
const today=()=>new Date().toISOString().slice(0,10)
const clone=x=>JSON.parse(JSON.stringify(x))
const emptyStore=()=>({version:3,accounts:[],overrides:{},checks:{},events:[],deleted:{}})
function readStore(){try{const s=JSON.parse(localStorage.getItem(STORE_KEY)||'null')||emptyStore();return Object.assign(emptyStore(),s,{accounts:s.accounts||[],overrides:s.overrides||{},checks:s.checks||{},events:s.events||[],deleted:s.deleted||{}})}catch{return emptyStore()}}
const writeStore=s=>localStorage.setItem(STORE_KEY,JSON.stringify(s))
const readSync=()=>{try{return Object.assign({owner:'888guoyajun',repo:'guogeflow',branch:'main',path:'data/competitor-state.json',token:''},JSON.parse(localStorage.getItem(SYNC_KEY)||'{}'))}catch{return {owner:'888guoyajun',repo:'guogeflow',branch:'main',path:'data/competitor-state.json',token:''}}}
const writeSync=s=>localStorage.setItem(SYNC_KEY,JSON.stringify(s))
const splitTags=s=>String(s||'').split(/[,，、\s]+/).map(x=>x.trim()).filter(Boolean).filter((x,i,a)=>a.indexOf(x)===i)
const isHit=w=>w.fans!=null&&w.likes!=null&&w.fans<50000&&w.likes>=500
const ratio=w=>w.fans>0&&w.likes!=null?(w.likes/w.fans*100).toFixed(1)+'%':'待核'
const accountUpdated=a=>Number(a.update_count||0)>0
function latest(a){return a.works.map(w=>w.captured_at||w.date||'').filter(Boolean).sort().at(-1)||''}
function mergeStates(a,b){const out=emptyStore(), accounts=new Map();[a,b].forEach(s=>(s?.accounts||[]).forEach(x=>accounts.set(x.key,clone(x))));out.accounts=[...accounts.values()];out.overrides=Object.assign({},a?.overrides||{},b?.overrides||{});out.checks=Object.assign({},a?.checks||{});Object.entries(b?.checks||{}).forEach(([k,v])=>{if(!out.checks[k]||String(v.checked_at||'')>=String(out.checks[k].checked_at||''))out.checks[k]=v});out.deleted=Object.assign({},a?.deleted||{});Object.entries(b?.deleted||{}).forEach(([k,v])=>{if(!out.deleted[k]||String(v.deleted_at||'')>=String(out.deleted[k].deleted_at||''))out.deleted[k]=v});const events=[...(a?.events||[]),...(b?.events||[])],seen=new Set();out.events=events.filter(e=>{const k=[e.type,e.key,e.at,e.detail].join('|');if(seen.has(k))return false;seen.add(k);return true}).sort((x,y)=>String(y.at).localeCompare(String(x.at))).slice(0,500);out.accounts=out.accounts.filter(x=>!out.deleted[x.key]);return out}
function applyLocal(base){const store=readStore(),accounts=[];base.filter(raw=>!store.deleted[raw.key]).forEach(raw=>{const a=clone(raw),o=store.overrides[a.key]||{},c=store.checks[a.key];Object.assign(a,o);a.account_tags=o.account_tags||a.account_tags||[];a.topic_tags=o.topic_tags||a.topic_tags||[];a.profile=o.profile||a.profile||'';a.checked_at=c?.checked_at||'';a.update_count=c?((a.works.length>Number(c.workCount||0)||latest(a)>String(c.latest||''))?1:0):0;a.status=c?(a.pending_count?'待处理':'已检查'):(a.status|| (a.pending_count?'待处理':'已检查'));accounts.push(a)});store.accounts.filter(m=>!store.deleted[m.key]).forEach(m=>{const a=clone(m),c=store.checks[a.key];a.account_tags=a.account_tags||[];a.topic_tags=a.topic_tags||[];a.platforms=a.platforms||[];a.works=a.works||[];a.pending_count=a.works.filter(w=>w.status==='待处理').length;a.checked_at=c?.checked_at||'';a.last_checked=c?.checked_at||'';a.update_count=0;a.status=c?'已检查':'待处理';accounts.push(a)});state.accounts=accounts;state.selected=new Set([...state.selected].filter(k=>accounts.some(a=>a.key===k)));renderFilters();updateCounts();render()}
function matches(a){const q=state.query.trim().toLowerCase(),text=[a.nickname,a.profile,...a.platforms,a.account_tags,a.topic_tags,a.works.map(w=>[w.title,w.category,w.tags,w.url].join(' '))].flat().join(' ').toLowerCase();if(q&&!text.includes(q))return false;if(state.account!=='all'&&!a.account_tags.includes(state.account))return false;if(state.topic!=='all'&&!a.topic_tags.includes(state.topic))return false;if(state.status==='updated'&&!accountUpdated(a))return false;if(state.status==='pending'&&a.status!=='待处理')return false;return true}
function currentList(){return state.discover?[]:state.accounts.filter(matches)}
function accountCard(a){const works=a.works.slice(0,3);return `<article class="card"><div class="accountHead"><div class="accountInfo"><label class="selectBox"><input type="checkbox" data-select="${esc(a.key)}" ${state.selected.has(a.key)?'checked':''} aria-label="选择 ${esc(a.nickname)}"></label><div class="avatar">${esc(initial(a.nickname))}</div><div><h3>${esc(a.nickname)}</h3><small>${esc(a.platforms.join(' / ')||'平台待核')} · ${a.works.length} 条作品${a.manual?' · 手动新增':''}</small></div></div><span class="status ${a.status==='待处理'?'pending':''}">${esc(a.status)}</span></div><div class="badges">${a.account_tags.map(x=>`<span class="badge">${esc(x)}</span>`).join('')}${a.topic_tags.map(x=>`<span class="badge topic">${esc(x)}</span>`).join('')}</div>${works.length?`<div class="works">${works.map(w=>`<button class="work" data-open="${esc(a.key)}"><h4>${esc(w.title)}</h4><p>${esc(w.date||'发布日期待核')} · ${esc(w.platform||'平台待核')}</p><p class="metrics">赞 ${fmt(w.likes)} · 粉 ${fmt(w.fans)}</p></button>`).join('')}</div>`:'<div class="noWorks">暂无作品快照，可在检查时补录原链接。</div>'}<div class="cardFoot"><span>最近检查 ${esc(a.checked_at||a.last_checked||'待核')} · ${a.pending_count?`待处理 ${a.pending_count} 条`:'暂无待处理'}</span><div class="actions"><button class="open" data-mark="${esc(a.key)}">标记已检查</button><button class="open" data-edit="${esc(a.key)}">编辑标签</button><button class="open danger" data-delete="${esc(a.key)}">删除账号</button><button class="open" data-open-account="${esc(a.key)}">查看账号</button></div></div></article>`}
function cards(){const list=state.discover?state.accounts.flatMap(a=>a.works.map(w=>({...w,account:a}))).filter(isHit).sort((a,b)=>(b.likes/b.fans)-(a.likes/a.fans)):state.accounts.filter(matches);$('#resultMeta').textContent=state.discover?`已核实门槛内候选 ${list.length} 条 · 仅按同一快照筛选`:`共 ${list.length} 个账号 · 作品快照 ${list.reduce((n,a)=>n+a.works.length,0)} 条`;if(state.discover){$('#cards').innerHTML=list.length?list.map(w=>`<article class="card"><div class="accountHead"><div class="accountInfo"><div class="avatar">${esc(initial(w.account.nickname))}</div><div><h3>${esc(w.account.nickname)}</h3><small>${esc(w.platform||'')} · ${esc(w.category||'未分类')}</small></div></div><span class="status">候选</span></div><div class="badges"><span class="badge">低粉快照</span><span class="badge topic">赞粉比 ${esc(ratio(w))}</span></div><div class="work"><h4>${esc(w.title)}</h4><p>${esc(w.date||'发布日期待核')} · 赞 ${fmt(w.likes)} · 粉 ${fmt(w.fans)}</p><p class="metrics">来源 ${esc(w.source||'待核')}</p></div><div class="cardFoot"><span>标题和数据只作线索，需查看原片</span>${w.url?`<a class="open" href="${esc(w.url)}" target="_blank" rel="noopener noreferrer">打开原作</a>`:''}</div></article>`).join(''):`<div class="empty">暂无符合门槛的作品</div>`;return}$('#cards').innerHTML=list.length?list.map(accountCard).join(''):`<div class="empty">暂无符合筛选条件。待处理优先核对原链接、作者、发布日期和互动快照。</div>`;syncSelectionControls()}
function updateCounts(){$('#allCount').textContent=state.accounts.length;$('#updatedCount').textContent=state.accounts.filter(accountUpdated).length;$('#pendingCount').textContent=state.accounts.filter(a=>a.status==='待处理').length}
function render(){ $$('#statusTabs button').forEach(b=>b.classList.toggle('active',b.dataset.status===state.status));$$('.pill[data-account]').forEach(b=>b.classList.toggle('active',b.dataset.account===state.account));$$('.pill[data-topic]').forEach(b=>b.classList.toggle('active',b.dataset.topic===state.topic));$('#discover').classList.toggle('active',state.discover);cards() }
function syncSelectionControls(){const current=currentList(),chosen=current.filter(a=>state.selected.has(a.key)).length;$('#selectedCount').textContent=state.selected.size;$('#bulkHint').textContent=state.selected.size?`已选择 ${state.selected.size} 个账号，可统一记录检查基线`:'可勾选多个账号后统一记录检查基线';$('#selectAll').disabled=state.discover||!current.length;$('#selectAll').checked=Boolean(current.length&&chosen===current.length)}
function renderFilters(){const groups=[['account_tags','.filters>div:first-child','account'],['topic_tags','.filters>div:nth-child(2)','topic']];groups.forEach(([field,sel,type])=>{const box=$(sel);if(!box)return;const label=box.querySelector('span');const vals=[...new Set(state.accounts.flatMap(a=>a[field]||[]))].sort();box.querySelectorAll(`button[data-${type}]`).forEach(b=>{if(b.dataset[type]!=='all'&&!vals.includes(b.dataset[type]))b.remove()});vals.forEach(v=>{if(![...box.querySelectorAll(`button[data-${type}]`)].some(b=>b.dataset[type]===v)){const b=document.createElement('button');b.className='pill';b.dataset[type]=v;b.textContent=v;box.append(b)}});if(label)box.prepend(label)})}
function openAccount(key){const a=state.accounts.find(x=>x.key===key);if(!a)return;$('#detailMeta').textContent=`${a.platforms.join(' / ')||'平台待核'} · 最近检查 ${a.checked_at||a.last_checked||'待核'}`;$('#detailTitle').textContent=a.nickname;$('#detailBody').innerHTML=`<div class="detailActions"><button class="open" data-mark="${esc(a.key)}">标记已检查</button><button class="open" data-edit="${esc(a.key)}">编辑标签</button><button class="open danger" data-delete="${esc(a.key)}">删除账号</button>${a.profile?`<a class="open" href="${esc(a.profile)}" target="_blank" rel="noopener noreferrer">打开主页</a>`:''}</div><div class="badges">${a.account_tags.concat(a.topic_tags).map(x=>`<span class="badge">${esc(x)}</span>`).join('')}</div>${a.works.length?a.works.map(w=>`<div class="detailWork"><h3>${esc(w.title)}</h3><div class="detailGrid"><div>发布日期<b>${esc(w.date||'待核')}</b></div><div>采集时间<b>${esc(w.captured_at||'待核')}</b></div><div>点赞<b>${fmt(w.likes)}</b></div><div>粉丝<b>${fmt(w.fans)}</b></div></div><p>来源 ${esc(w.source||'待核')} · 状态 ${esc(w.status)}</p>${w.missing.length?`<p class="pending">待核字段 ${esc(w.missing.join('、'))}</p>`:''}${w.url?`<a href="${esc(w.url)}" target="_blank" rel="noopener noreferrer">${esc(w.url)}</a>`:''}<div class="draftActions"><button class="open" data-draft="doctor" data-draft-account="${esc(a.key)}" data-draft-work="${esc(w.id)}">生成医生 IP 选题</button><button class="open" data-draft="patient" data-draft-account="${esc(a.key)}" data-draft-work="${esc(w.id)}">改写患者故事</button><button class="open" data-draft="drama" data-draft-account="${esc(a.key)}" data-draft-work="${esc(w.id)}">生成医疗短剧脚本</button></div></div>`).join(''):'<div class="empty">暂无作品快照</div>'}`;$('#detail').showModal()}
function readDrafts(){try{return JSON.parse(localStorage.getItem(DRAFT_KEY)||'[]')||[]}catch{return[]}}
function saveDraftRecord(record){const drafts=readDrafts();drafts.unshift(record);localStorage.setItem(DRAFT_KEY,JSON.stringify(drafts.slice(0,100)))}
function cleanTitle(w){return String(w?.title||'原作标题待核').replace(/\s+/g,' ').trim()}
function draftDoctor(a,w){const title=cleanTitle(w);return `【医生 IP 选题草稿】

账号：${a.nickname}
平台：${a.platforms.join(' / ')||'平台待核'}
参考作品：${title}

选题标题
${a.nickname}的医生视角：把“${title.slice(0,36)}”讲清楚

开头钩子
很多人刷到这类情况时，先想到的是最简单的结论。医生 IP 选题先把“哪些情况需要核对、哪些说法不能直接套用”讲明白。

内容结构
1. 还原用户会遇到的具体场景，不复制原作文案。
2. 由医生解释判断路径、检查依据和需要补充的信息。
3. 给出就医沟通清单，让观众知道下一步该准备什么。
4. 用一个常见误区收束，提醒观众不要把个案当成普遍结论。

证据安排
优先使用已核实的指南、检查结果和医生本人确认内容。原作里的疗效、时间和个案结果全部标为待核。

结尾动作
评论区留下“检查”或“就医”，引导观众先整理问题，再进行正规咨询。

合规门禁
不承诺疗效，不使用“保证、根治、绝对有效”等表述，不把原作个案改成普遍医疗结论。

待核事项
原作链接、医生身份、医学结论、病例授权、发布平台要求。`}
function draftPatient(a,w){const title=cleanTitle(w);return `【患者故事改写草稿】

账号：${a.nickname}
平台：${a.platforms.join(' / ')||'平台待核'}
参考作品：${title}

改写标题
从慌乱到重新安排生活：一位患者的就医记录

第一人称开场
我最开始记住的不是某个结论，而是那段时间每天都在担心“会不会继续变化”。这次改写保留情绪和行动线，重新组织表达，不复刻原作句子。

故事推进
1. 发现问题时的真实反应和生活影响。
2. 做过哪些核对，哪些信息仍然缺失。
3. 和医生沟通后，自己改变了哪些安排。
4. 一段时间后的感受，只写本人能证明的变化。

转折
真正让人安心的不是一句“马上就好”，而是把检查、复诊和日常记录一项项做好，知道每一步为什么做。

结尾互动
如果你也在记录类似经历，可以分享自己最想核对的一个问题。具体治疗方案请交给正规医疗机构判断。

改写边界
保留患者视角和经历结构，删除未经证实的疗效承诺，不代替医生诊断，不暴露姓名、联系方式和可识别病历信息。

待核事项
原作是否获得本人授权、时间线、检查结果、医生意见、平台医疗内容规范。`}
function draftDrama(a,w){const title=cleanTitle(w);return `【医疗短剧脚本草稿】

片名
《先别急着下结论》

参考账号：${a.nickname}
参考作品：${title}
建议时长：60—90 秒
人物：患者、家属、医生

第一场｜候诊区｜白天
患者：我刷到的说法都不一样，我现在该听谁的？
家属：先把你看到的内容和自己的情况记下来，别急着照着网上的方法做。

第二场｜诊室｜白天
医生：我们先确认症状、时间和已经做过的检查。网上一个人的经历，不能直接替代你的判断。
患者：所以我应该先准备问题，再看检查结果？
医生：对，先把事实核对清楚，再讨论下一步。

第三场｜走廊｜白天
家属：原来真正重要的是把过程记录下来，而不是追着一句“马上见效”。
患者：我先把复诊时间、检查资料和想问的问题整理好。

第四场｜结尾口播
旁白：医疗内容可以帮助你准备问题，具体诊断和治疗请交给正规医疗机构。郭哥 AI 只做结构改写，不替代医生判断。

医学审核点
疾病名称、检查、治疗方式、时间和疗效均需由医生审核。任何个案结果只能作为人物经历，不能写成普遍承诺。

制作提示
保留真实停顿和犹豫感，避免夸张表演。医院场景、医生身份、患者肖像和声音均需取得相应授权。`}
function generateDraft(kind,a,w){return kind==='doctor'?draftDoctor(a,w):kind==='patient'?draftPatient(a,w):draftDrama(a,w)}
function openDraft(kind,key,id){const a=state.accounts.find(x=>x.key===key),w=a?.works.find(x=>x.id===id);if(!a||!w)return;const text=generateDraft(kind,a,w),labels={doctor:'医生 IP 选题',patient:'患者故事改写',drama:'医疗短剧脚本'};saveDraftRecord({type:kind,key,id,account:a.nickname,title:labels[kind],at:new Date().toISOString(),text});$('#draftMeta').textContent=`${labels[kind]} · ${a.nickname}`;$('#draftTitle').textContent=labels[kind];$('#draftBody').value=text;$('#draftDialog').showModal()}
async function copyDraft(){const text=$('#draftBody').value;try{await navigator.clipboard.writeText(text);$('#draftNotice').textContent='已复制到剪贴板。'}catch{$('#draftBody').select();document.execCommand('copy');$('#draftNotice').textContent='已尝试复制，请检查剪贴板。'}}
function downloadDraft(){const blob=new Blob([$('#draftBody').value],{type:'text/plain;charset=utf-8'}),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=`郭哥-${$('#draftTitle').textContent}-${today()}.txt`;a.click();URL.revokeObjectURL(url);$('#draftNotice').textContent='已下载纯文本草稿。'}
function openForm(key){state.editingKey=key||null;const a=key&&state.accounts.find(x=>x.key===key);$('#formMode').textContent=a?(a.manual?'手动账号':'原始账号'):'本地账号';$('#formTitle').textContent=a?'编辑账号标签':'手动新增账号';$('#fNickname').value=a?.nickname||'';$('#fPlatform').value=a?.platforms?.join(' / ')||'';$('#fProfile').value=a?.profile||'';$('#fAccountTags').value=a?.account_tags?.join(', ')||'';$('#fTopicTags').value=a?.topic_tags?.join(', ')||'';$('#accountForm').showModal()}
function saveAccount(){const nickname=$('#fNickname').value.trim();if(!nickname){$('#fNickname').focus();return}const store=readStore(),key=state.editingKey;if(key){const a=state.accounts.find(x=>x.key===key);const patch={account_tags:splitTags($('#fAccountTags').value),topic_tags:splitTags($('#fTopicTags').value),profile:$('#fProfile').value.trim()};if(a?.manual){const m=store.accounts.find(x=>x.key===key);if(m)Object.assign(m,patch,{nickname,platforms:splitTags($('#fPlatform').value||'平台待核')})}else store.overrides[key]=patch;store.events.unshift({type:'tag_edit',key,nickname,at:new Date().toISOString(),detail:`账号标签：${patch.account_tags.join('、')||'无'}，专题：${patch.topic_tags.join('、')||'无'}`})}else{const id='manual:'+Date.now();const m={key:id,nickname,platforms:splitTags($('#fPlatform').value||'平台待核'),profile:$('#fProfile').value.trim(),account_tags:splitTags($('#fAccountTags').value),topic_tags:splitTags($('#fTopicTags').value),last_checked:'',update_count:0,pending_count:0,status:'待处理',source:'手动新增',manual:true,works:[]};store.accounts.unshift(m);store.events.unshift({type:'account_add',key:id,nickname,at:new Date().toISOString(),detail:'手动新增账号'})}writeStore(store);$('#accountForm').close();applyLocal(state.source)}
function markCheckedMany(keys){const store=readStore(),at=today(),names=[];keys.forEach(key=>{const a=state.accounts.find(x=>x.key===key);if(!a)return;store.checks[key]={checked_at:at,workCount:a.works.length,latest:latest(a)};names.push(a.nickname)});if(!names.length)return;store.events.unshift({type:keys.length>1?'checked_bulk':'checked',key:keys.join(','),nickname:names.slice(0,3).join('、')+(names.length>3?' 等':''),at:new Date().toISOString(),detail:`批量检查 ${names.length} 个账号`});writeStore(store);state.selected.clear();applyLocal(state.source);if($('#detail').open&&keys.length===1)openAccount(keys[0])}
function deleteAccount(key){const a=state.accounts.find(x=>x.key===key);if(!a||!confirm(`确定删除账号“${a.nickname}”？原始快照不会被修改，但该账号会在本地和同步状态中隐藏。`))return;const store=readStore();store.deleted[key]={nickname:a.nickname,deleted_at:new Date().toISOString()};store.accounts=store.accounts.filter(x=>x.key!==key);delete store.overrides[key];delete store.checks[key];store.events.unshift({type:'account_delete',key,nickname:a.nickname,at:new Date().toISOString(),detail:'删除账号'});writeStore(store);state.selected.delete(key);if($('#detail').open)$('#detail').close();applyLocal(state.source)}
function openHistory(){const events=readStore().events||[];$('#historyBody').innerHTML=events.length?events.map(e=>`<div class="historyItem"><b>${e.type==='checked_bulk'?'批量检查':e.type==='checked'?'已检查':e.type==='tag_edit'?'标签编辑':e.type==='account_delete'?'删除账号':'新增账号'}</b><span>${esc(e.nickname||e.key)} · ${new Date(e.at).toLocaleString('zh-CN')}</span><p>${esc(e.detail||'')}</p></div>`).join(''):'<div class="empty">暂无本地更新记录</div>';$('#historyDialog').showModal()}
function openSync(){const c=readSync();$('#sOwner').value=c.owner;$('#sRepo').value=c.repo;$('#sBranch').value=c.branch;$('#sPath').value=c.path;$('#sToken').value=c.token||'';$('#syncDialog').showModal()}
function saveSync(){const c={owner:$('#sOwner').value.trim(),repo:$('#sRepo').value.trim(),branch:$('#sBranch').value.trim(),path:$('#sPath').value.trim(),token:$('#sToken').value.trim()};if(!c.owner||!c.repo||!c.branch||!c.path)return;writeSync(c);$('#syncDialog').close();$('#notice').textContent='同步设置已保存。'}
function apiUrl(c){return `https://api.github.com/repos/${encodeURIComponent(c.owner)}/${encodeURIComponent(c.repo)}/contents/${c.path.split('/').map(encodeURIComponent).join('/')}`}
function decodeBase64(s){const bytes=Uint8Array.from(atob(s.replace(/\s/g,'')),c=>c.charCodeAt(0));return new TextDecoder().decode(bytes)}
function encodeBase64(s){const bytes=new TextEncoder().encode(s);let binary='';for(let i=0;i<bytes.length;i+=0x8000)binary+=String.fromCharCode(...bytes.subarray(i,i+0x8000));return btoa(binary)}
async function fetchRemote(c,withSha=false){const headers={Accept:'application/vnd.github+json'};if(c.token)headers.Authorization=`Bearer ${c.token}`;const url=withSha?apiUrl(c):`https://raw.githubusercontent.com/${c.owner}/${c.repo}/${c.branch}/${c.path}?t=${Date.now()}`;const r=await fetch(url,{headers,cache:'no-store'});if(!r.ok)throw Error(`GitHub 返回 ${r.status}`);if(withSha){const d=await r.json();return {state:JSON.parse(decodeBase64(d.content)),sha:d.sha}}return {state:await r.json(),sha:null}}
async function syncPull(){const c=readSync();$('#notice').textContent='正在从 GitHub 拉取同步状态…';try{const remote=await fetchRemote(c,false),merged=mergeStates(readStore(),remote.state);writeStore(merged);applyLocal(state.source);$('#notice').textContent=`已从 GitHub 拉取同步状态 · ${merged.events.length} 条记录`;}catch(e){$('#notice').textContent=`拉取失败：${e.message}`}}
async function syncPush(){const c=readSync();if(!c.token){alert('推送到 GitHub 需要在“同步设置”中填写 Fine-grained Token。');openSync();return}$('#notice').textContent='正在合并并推送到 GitHub…';try{const remote=await fetchRemote(c,true),merged=mergeStates(readStore(),remote.state),body={message:'sync competitor library state',content:encodeBase64(JSON.stringify(merged,null,2)+'\n'),branch:c.branch};if(remote.sha)body.sha=remote.sha;const headers={Accept:'application/vnd.github+json',Authorization:`Bearer ${c.token}`,'Content-Type':'application/json'};const r=await fetch(apiUrl(c),{method:'PUT',headers,body:JSON.stringify(body)});if(!r.ok)throw Error(`GitHub 写入失败 ${r.status}`);writeStore(merged);applyLocal(state.source);$('#notice').textContent=`已推送到 GitHub · ${merged.events.length} 条记录`;}catch(e){$('#notice').textContent=`推送失败：${e.message}`}}
async function load(){ $('#notice').textContent='正在读取低粉爆款库本地快照…';try{const url=document.body.dataset.dataUrl||window.COMPETITOR_DATA_URL||'/competitors/data';const r=await fetch(url,{cache:'no-store'});if(!r.ok)throw Error('数据接口返回 '+r.status);const d=await r.json();state.source=d.accounts||[];state.notice=`数据源：低粉爆款库本地快照 · ${d.stats.works} 条作品 · ${d.notice}`;$('#notice').textContent=state.notice;applyLocal(state.source)}catch(e){$('#notice').textContent='读取失败：'+e.message;$('#cards').innerHTML='<div class="empty">无法读取本地快照，请先启动郭哥 AI 工作台服务或打开线上数据文件。</div>'}}
$('#statusTabs').addEventListener('click',e=>{const b=e.target.closest('button[data-status]');if(b){state.status=b.dataset.status;state.discover=false;render()}})
$('.filters').addEventListener('click',e=>{const b=e.target.closest('.pill');if(!b)return;if(b.dataset.account!=null){state.account=b.dataset.account;state.discover=false;render()}if(b.dataset.topic!=null){state.topic=b.dataset.topic;state.discover=false;render()}})
$('#search').addEventListener('input',e=>{state.query=e.target.value;state.discover=false;render()})
$('#discover').addEventListener('click',()=>{state.discover=!state.discover;render()})
$('#selectAll').addEventListener('change',e=>{currentList().forEach(a=>e.target.checked?state.selected.add(a.key):state.selected.delete(a.key));render()})
$('#bulkCheck').addEventListener('click',()=>{if(!state.selected.size){alert('请先勾选要检查的账号。');return}markCheckedMany([...state.selected])})
$('#refresh').addEventListener('click',load);$('#addAccount').addEventListener('click',()=>openForm());$('#history').addEventListener('click',openHistory);$('#syncSettings').addEventListener('click',openSync);$('#syncPull').addEventListener('click',syncPull);$('#syncPush').addEventListener('click',syncPush);$('#close').addEventListener('click',()=>$('#detail').close());$$('[data-close-form]').forEach(b=>b.addEventListener('click',()=>$('#accountForm').close()));$$('[data-close-sync]').forEach(b=>b.addEventListener('click',()=>$('#syncDialog').close()));$('[data-close-history]').addEventListener('click',()=>$('#historyDialog').close());$('#saveAccount').addEventListener('click',e=>{e.preventDefault();saveAccount()});$('#saveSync').addEventListener('click',e=>{e.preventDefault();saveSync()})
$('#closeDraft').addEventListener('click',()=>$('#draftDialog').close());$('#copyDraft').addEventListener('click',copyDraft);$('#downloadDraft').addEventListener('click',downloadDraft)
$('#cards').addEventListener('click',e=>{const input=e.target.closest('[data-select]');if(input){e.stopPropagation();input.checked?state.selected.add(input.dataset.select):state.selected.delete(input.dataset.select);syncSelectionControls();return}const b=e.target.closest('[data-mark],[data-edit],[data-delete],[data-open-account],[data-open]');if(!b)return;const key=b.dataset.mark||b.dataset.edit||b.dataset.delete||b.dataset.openAccount||b.dataset.open;if(b.dataset.mark)markCheckedMany([key]);else if(b.dataset.edit)openForm(key);else if(b.dataset.delete)deleteAccount(key);else openAccount(key)})
$('#detailBody').addEventListener('click',e=>{const draft=e.target.closest('[data-draft]');if(draft){openDraft(draft.dataset.draft,draft.dataset.draftAccount,draft.dataset.draftWork);return}const b=e.target.closest('[data-mark],[data-edit],[data-delete]');if(!b)return;const key=b.dataset.mark||b.dataset.edit||b.dataset.delete;if(b.dataset.edit){$('#detail').close();openForm(key)}else if(b.dataset.delete)deleteAccount(key);else markCheckedMany([key])})
load()
