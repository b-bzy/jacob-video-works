from projects import *
from html import escape
from urllib.parse import quote
import re
home=P.cwd().parent
def url(p):
 assert p.exists(),p
 return quote(os.path.relpath(p,home),safe='/.-_')
def link(p,t):
 return f'<a href="{url(p)}" target="_blank" rel="noopener">{escape(t)}</a>'
def stamp(t):return '%02d:%02d'%divmod(int(t),60)
html='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Jacob · 口播成片</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#20211f;background:#f5f4ee;font:15px/1.65 -apple-system,BlinkMacSystemFont,"PingFang SC",sans-serif}
main{max-width:1250px;padding:0 36px 56px;margin:auto}header,.switch,.top,.tabs,.cols,.bar,.chap,.assets,footer,.links{display:flex;align-items:center;gap:14px;flex-wrap:wrap}
header,.top,.bar,footer{justify-content:space-between}header{padding:20px 0;border-bottom:1px solid #c6c5be}
.logo,small,.no,.badge,time{font:600 12px/1.5 ui-monospace,monospace;letter-spacing:1px}.logo{font-size:15px}.logo:before{content:"";display:inline-block;width:12px;height:12px;background:#fc3a37;margin-right:10px;transform:skew(-15deg)}
a{color:inherit;text-decoration-color:#b9b9ad;text-underline-offset:4px}a:hover{color:#ae201c;text-decoration-color:currentColor}
button{cursor:pointer;font:inherit;color:inherit;background:none;border:1px solid #d0cfc7;padding:7px 14px;border-radius:6px}button:hover{border-color:#343431}button[aria-pressed=true]{color:white;background:#20211f;border-color:#20211f}.tabs{gap:9px;padding:22px 0}.no{opacity:.7;margin-right:10px}button:focus-visible,a:focus-visible{outline:3px solid #3578dd;outline-offset:3px}
.top{margin:6px 0 18px}h1{font-size:clamp(26px,3vw,38px);line-height:1.32;letter-spacing:-1px;margin:0 0 6px}small{color:#696963;letter-spacing:.2px}.switch{gap:6px}.switch button{font-size:14px}
.cols{display:grid;grid-template-columns:minmax(0,2.04fr) minmax(290px,1fr);gap:24px;align-items:start}
.stage{display:flex;align-items:center;justify-content:center;aspect-ratio:16/9;background:#161715;border-radius:9px;overflow:hidden}.stage.vertical{aspect-ratio:auto;height:min(78vh,780px)}video{width:100%;height:100%;display:block;object-fit:contain;min-width:0}
.chap{gap:6px;margin-top:12px}.chap button{font-size:13px;padding:5px 9px}.chap button.active{background:#20211f;color:white;border-color:#20211f;box-shadow:inset 0 -3px var(--accent)}time{margin-right:5px;letter-spacing:0}.links{margin-top:16px;font-size:14px;gap:10px 17px}
aside{padding:22px 22px 18px;border-radius:10px;border:1px solid #deded5;background:#fffefb}h2{font-size:17px;margin:0}p{margin:12px 0;white-space:pre-wrap}.body{line-height:1.75;font-size:14px}.tags{color:#66665b;font-size:13px}.copy{font-size:13px;padding:4px 9px}.note{background:#fff3ce;border-left:3px solid #c38b12;padding:10px 12px;font-size:14px;margin:16px 0}
.assets{display:grid;grid-template-columns:1.333fr .75fr 1.777fr;align-items:start;gap:18px;margin:15px 0}.assets img{display:block;width:100%;border-radius:6px;border:1px solid #0001;margin-bottom:8px}.assets a{font-size:13px;text-decoration:none;color:#57574d}.assets a:hover{color:#b42323}section{border-top:1px solid #cbcbc3;margin-top:28px;padding-top:20px}
footer{margin-top:32px;border-top:1px solid #cbcbc3;padding-top:17px;color:#64645c;font-size:13px}.meta{font-size:13px;color:#686860}.badge{background:var(--accent);color:#161615;padding:3px 6px;border-radius:3px}article[hidden]{display:none}
@media(max-width:860px){main{padding:0 16px 30px}.cols{grid-template-columns:1fr}.assets{gap:7px}.tabs button{font-size:14px;padding:7px 8px}.no{margin-right:6px}.top{gap:10px}.assets a{font-size:12px}header{font-size:13px}.stage.vertical{height:70vh}.tabs{padding:16px 0;gap:6px}aside{padding:16px}.links{gap:9px 13px}.bar{gap:7px}}
</style><main><header><span class=logo>JACOB / 12.20</span><span class=meta>2 期口播　·　4 条成片　·　6 张封面　·　未发布</span></header>
<nav class=tabs aria-label="作品"><button aria-pressed="true"><span class=no>01</span>B端产品岗位全景</button><button aria-pressed="false"><span class=no>02</span>周复盘</button></nav>'''
for i in [1,2]:
 d,da,name,b=info(i);q=read(d/'plan.json')
 docs=b/'01_稿件';out=b/'04_发布材料';src=b/'05_过程素材/01_封面迭代';cfg=read(src/'config.json');a=read(out/'上传清单.json')
 note='' if i==1 else '<div class=note>约 00:39 起，视频号单篇播放量在口播中为六七百，白板标注为 1000+。字幕沿用口述，发布文案只列总量。</div>'
 h,v=b/(name+'_横屏B站版.mp4'),b/(name+'_竖屏版.mp4')
 poster=b/'05_过程素材/08_视频预览与小样/预览图.jpg'
 if not poster.exists():sp.run(['ffmpeg','-v','error','-ss','2.00','-i',h,'-frames:v','1','-q:v','2',poster],check=True)
 copy=(out/'发布材料.md').read_text()
 title,body,tags=[escape(re.search(r'## '+l+r'\s*\n(.*?)\n## ',copy,re.S)[1].strip()) for l in ['标题','正文','标签']]
 chapters=''.join(f'<button data-sec="{t}"><time>{stamp(t)}</time>{label}</button>' for t,label in q['chapters'])
 assets=''.join(f'<a href="{url(b/a["platforms"][pl][1])}" target="_blank"><img alt="{title} {s}" src="{url(b/a["platforms"][pl][1])}">{s}　{m}</a>' for pl,s,m in [('B站','4∶3','B站'),('抖音','3∶4','小红书、抖音'),('YouTube','16∶9','视频号、快手、YouTube')])
 accent,cover=('#ff5354','Q 版') if i==1 else ('#b8f22c','黏土定格')
 html+=f'''<article style="--accent:{accent}" {'hidden' if i==2 else ''}>
 <div class=top><div><h1>{title}</h1><small>{stamp(q['total'])}　/　30 FPS　/　{read(d/'preset.json')['name']}　/　{len(q['chapters'])} 章</small></div>
 <div class=switch><button aria-pressed=true>横屏 16∶9</button><button aria-pressed=false>竖屏 9∶16</button></div></div>
 <div class=cols><div><div class=stage><video playsinline controls preload=metadata aria-label="{name}" poster="{url(poster)}" src="{url(h)}" data-h="{url(h)}" data-v="{url(v)}" data-cover="{url(next((b/'03_封面文件').glob('封面_首帧*')))}"></video></div>
 <div class=chap>{chapters}</div><div class=links>{link(h,'横屏 MP4')}{link(v,'竖屏 MP4')}{link(docs/'剪辑稿.md','剪辑稿')}{link(docs/'画面安排.md','画面安排')}{link(docs/(name+'.srt'),'横屏字幕')}{link(docs/(name+'_竖屏.srt'),'竖屏字幕')}{link(out/'验收报告.md','验收报告')}</div>{note}</div>
 <aside><div class=bar><h2>发布文案</h2><button class=copy>复制全文</button></div><p class=body>{body}</p><p class=tags>{tags}</p><div class=links>{link(out/'发布材料.md','文案与标签')}{link(out/'上传清单.json','平台上传清单')}</div></aside></div>
 <section><div class=bar><h2>封面　<span class=badge>{cover}</span></h2><small>点击查看原图</small></div><div class=assets>{assets}</div>
 <div class=links>{link(next((b/'03_封面文件').glob('封面_首帧*')),'竖屏首帧')}{link(src/'ImageGen.png','ImageGen 场景母图')}{link(src/'提示词.txt','实际提示词')}{link(src/'封面方案.md','封面方案')}{link(b/'00_作品说明.md','工程说明')}{link(b,'作品目录')}</div></section>
 <p class=meta>ChatCut 工程「{name} · 1220」　01 可改口播切点和字幕，02 / 03 为已合成的横竖版本。</p></article>'''
html+='<footer><span>本地文件　/　保留原片和工程所引用的文件路径</span>'+link(home.parent/'Jacob风格库/README.md','Jacob 风格库')+link(home.parent/'Jacob风格库/jacob-pipeline/SKILL.md','自动流程')+'</footer></main>'
html+=r'''<script>
const all=(s,n=document)=>[...n.querySelectorAll(s)],articles=all('article'),tabs=all('.tabs button');
function mark(btns,id){btns.forEach((b,i)=>b.setAttribute('aria-pressed',i===id))}
tabs.forEach((b,i)=>b.onclick=()=>{mark(tabs,i);articles.forEach((a,k)=>{a.hidden=i!==k;if(a.hidden)a.querySelector('video').pause()})});
articles.forEach(a=>{
 const get=s=>a.querySelector(s),v=get('video'),switches=all('.switch button',a),cs=all('.chap button',a),poster=v.poster;
 let vertical=0,offset=()=>vertical/30;
 switches.forEach((btn,i)=>btn.onclick=()=>{
 if(i===vertical)return;
 const play=!v.paused,t=Math.max(0,v.currentTime-offset());v.pause();vertical=i;mark(switches,i);
 get('.stage').classList.toggle('vertical',!!i);v.poster=i?v.dataset.cover:poster;
 v.onloadedmetadata=()=>{v.onloadedmetadata=null;if(t>0)v.currentTime=t+offset();if(play)v.play().catch(()=>{})};
 v.src=i?v.dataset.v:v.dataset.h;v.load()});
 cs.forEach(btn=>btn.onclick=()=>{v.currentTime=Number(btn.dataset.sec)+offset();v.play().catch(()=>{})});
 function chapter(){let id=0;cs.forEach((btn,k)=>{if(v.currentTime+0.01>=Number(btn.dataset.sec)+offset())id=k});cs.forEach((btn,k)=>btn.classList.toggle('active',k===id))}
 v.addEventListener('timeupdate',chapter);chapter();
 const cp=get('.copy');cp.onclick=async()=>{const val=['h1','.body','.tags'].map(x=>get(x).textContent).join('\n\n');
 try{await navigator.clipboard.writeText(val);cp.textContent='已复制'}catch{const tmp=document.createElement('textarea');document.body.append(tmp);tmp.value=val;tmp.select();cp.textContent=document.execCommand('copy')?'已复制':'请选中文案复制';tmp.remove()}setTimeout(()=>cp.textContent='复制全文',1800)};
});
</script></html>'''
(home/'预览.html').write_text(html)
