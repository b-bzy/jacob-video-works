from common import *
items=[]
for i in (1,2):
 q,name,orig,base,d=project(i); spec=read(d/'分镜/任务.json')
 items.append(dict(title=['B 端产品岗位全景','第一周复盘'][i-1],files=[str(target(i,v).relative_to(OUT)) for v in (False,True)]+[name+'/过程文件/05_过程素材/验收/横竖同看.mp4'],chap=spec['chapters'],shots=[[t['span'][0],t['question']]for t in spec['segments']]))
(OUT/'剪辑审看.html').write_text("""<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>剪辑审看 · 两部作品</title>
<style>
*{box-sizing:border-box}body{background:#151717;color:#f6f3e9;font:16px system-ui;margin:0 auto;padding:3vh 4vw;max-width:1900px}
header,nav,footer{display:flex;align-items:center;gap:8px;flex-wrap:wrap}header{justify-content:space-between;padding-bottom:20px}
button,a{font:inherit;background:transparent;border:none;color:#b9bfc0;cursor:pointer;padding:10px 14px;border-radius:9px;text-decoration:none}
button:hover,a:hover{background:#303534;color:white}button[aria-pressed=true]{background:#daf883;color:#122014}
#works button{font-size:clamp(17px,1.65vw,28px);font-weight:650}#works button[aria-pressed=true]{color:#daf883;background:transparent;box-shadow:inset 0 -2px;border-radius:0}
main{display:grid;grid-template-columns:1fr minmax(265px,23%);gap:22px}video,aside{width:100%;height:68vh;min-width:0;background:#0b0d0c;border-radius:12px}
aside{padding:12px;background:#202323;overflow:auto}aside button{font-size:14px;display:flex;gap:14px;align-items:baseline;text-align:left;width:100%;padding:12px;line-height:1.55}time{font-variant-numeric:tabular-nums;opacity:.7}
footer{margin-top:17px;font-size:14px}a{margin-left:auto}p{color:#919c99;font-size:14px}#chap button{padding:7px 12px}
@media(max-width:830px){main{display:flex;flex-direction:column}video{height:50vh}aside{height:26vh}button{padding:8px}header{gap:16px}}
</style>
<header><nav id="works"></nav><nav id="formats"></nav></header>
<main><video id="player" playsinline controls preload="metadata"></video><aside id="shots" aria-label="镜头跳转"></aside></main>
<footer><nav id="chap"></nav><a id="file">打开视频 ↗</a></footer><p id="desc"></p>
<script>
const films="""+json.dumps(items,ensure_ascii=False)+""";
const by=id=>document.getElementById(id), video=by('player'), marks=[0,0];
let w=0,m=0,modeNames=['横屏 4K','竖屏 4K','横竖对照短片'];
function buttons(id,titles,click){
by(id).replaceChildren(...titles.map((name,i)=>{const b=document.createElement('button');b.textContent=name;b.onclick=()=>click(i);return b}))
}
function active(id,k){Array.from(by(id).children).forEach((b,i)=>b.setAttribute('aria-pressed',i===k))}
function jump(t){video.currentTime=t+(m===1?1/30:0);video.play().catch(()=>{})}
function loadFilm(j,k){
if(m!==2&&video.readyState)marks[w]=Math.max(0,video.currentTime-(m===1?1/30:0));
const resume=!video.paused; w=j;m=k;const f=films[w],short=m===2;
video.pause();video.src=f.files[m];by('file').href=f.files[m];
video.onloadedmetadata=()=>{if(!short&&marks[w]>0) video.currentTime=marks[w]+(m===1?1/30:0);if(resume)video.play().catch(()=>{})};
active('works',w);active('formats',m);by('chap').hidden=short;by('chap').style.display=short?'none':'flex';
buttons('chap',f.chap.map(c=>c.name),i=>jump(f.chap[i].start));
const entries=short?(w?[[0,'全网播放与互动'],[6.53,'试讲与返稿'],[15.27,'自动剪辑与分发'],[25.77,'夜间录制与次日发布']]:[[0,'售前与方案'],[9.33,'产品交付'],[20.73,'Agent 目标偏移']]):f.shots;
buttons('shots',entries.map(t=>t[1]),i=>jump(entries[i][0]));
Array.from(by('shots').children).forEach((b,i)=>{const t=document.createElement('time'),s=Math.floor(entries[i][0]);t.textContent=[Math.floor(s/60),s%60].map(n=>String(n).padStart(2,'0')).join(':');b.prepend(t)});
by('desc').textContent=short?'取自横竖两版的同一时刻，预览已缩小。':'点选镜头或章节可跳转。切换横竖版会保留播放位置。';
let last=-1;video.ontimeupdate=()=>{const t=video.currentTime-(m===1?1/30:0),i=Math.max(0,entries.findLastIndex(r=>r[0]<=t));if(i===last)return;last=i;active('shots',i);active('chap',f.chap.findLastIndex(r=>r.start<=t));const a=by('shots');a.scrollTop=a.children[i].offsetTop-a.children[0].offsetTop-a.clientHeight*.35};
}
buttons('works',films.map(f=>f.title),j=>loadFilm(j,m));buttons('formats',modeNames,k=>loadFilm(w,k));loadFilm(0,0)
</script></html>""")
