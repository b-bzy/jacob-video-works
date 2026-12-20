from common import *
import csv,collections
for i in (1,2):
 q,name,orig,base,d=project(i)
 p=d.parent;e=d/'工程';s=d/'分镜';a=d/'验收'
 spec=read(s/'任务.json'); rows=read(s/'分镜.json')
 z=e/'重导';z.mkdir(exist_ok=True)
 for f in ['review_inputs.py','check_plan.py']:
  shutil.copy2(ROOT/'jacob-cut/scripts'/f,z/f)
 shutil.copy2(D/('bheads.json' if i==1 else 'wheads.json'),z)
 (z/'common.py').write_text("""from pathlib import Path
import os,sys,json,subprocess as sp
D=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text())
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2))
def project(i):
 d=D.parents[1];base=d.parents[1]
 return read(d/'plan.json'),base.name,None,base,d
def target(i,v):
 return D/(project(i)[1]+('_竖屏_重导.mp4' if v else '_横屏_重导.mp4'))
""")
 content=(D/'export.py').read_text().replace("i=int(sys.argv[1]);v=sys.argv[2]=='v'",f"i={i};assert sys.argv[1] in ('h','v');v=sys.argv[1]=='v'").replace('sys.argv[3:]','sys.argv[2:]').replace("d/'验收'/(key+'实轨.json')","D/(key+'实轨.json')").replace("d/'工程'/(key+'章节.txt')","D/(key+'章节.txt')")
 (z/'重导.py').write_text(content)
 with (p/'01_稿件/全片镜头表.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['镜号','起始秒','结束秒','章节','问题','口播','镜头类型','选择依据','视觉入点','视觉出点','画面文件','原片证据','备选思路'])
  for t,r in zip(spec['segments'],rows,strict=True):
   assert t['id']==r['id']
   w.writerow([t['id'],*t['span'],spec['chapters'][t['chapter']-1]['name'],t.get('question'),t.get('cue'),{'line_art':'线稿','annotation':'批注','evidence':'原片局部','hold':'保留原片'}.get(r['pick'],r['pick']),r['reason'],*r.get('range',['','']),r.get('asset',''),r.get('sourceFrame',''),' / '.join(o['idea'] for o in r['options'] if o['type']!=r['pick'])])
 if (a/'横屏实轨.json').exists():
  if not (e/'原切点计划.json').exists():shutil.copy2(d/'plan.json',e/'原切点计划.json')
  q.update(src=str(next((d/'原片').glob('*.mp4'))),fx=read(a/'横屏实轨.json'),chapters=spec['chapters'])
  save(d/'plan.json',q)
 c=collections.Counter(r['pick'] for r in rows); print(name,c)
 note='原片中视频号播放量的口述估计与白板记录有出入。口述为六七百，白板为 1000+。保留本人说法和当时记录，发布前建议核对统计时点。' if i==2 else '销售、售前、产品与研发各章都保留岗位原图，新增线稿辅助解释分工。'
 doc=f"""# {name} · 4K 剪辑审看

原片 {q['sourceDuration']:.2f} 秒，保留 {len(q['clips'])} 段，经删停顿和保调变速剪至 {q['total']:.2f} 秒。{len(spec['chapters'])} 章，共 {len(rows)} 个分镜决策，含 {c['line_art']} 段线稿、{c['evidence']} 段原片局部和 {c['annotation']} 段原片批注。

{note}

横版为 3840 × 2160，竖版为 2160 × 3840，均为 30 fps。竖版多一帧封面，声音和字幕同步后移。原始录屏为 {'856 × 854' if i==1 else '870 × 836'}，录屏和人像区域经放大及轻度锐化。章节条、字幕和线稿按成片布局单独绘制。

## 材料位置

- 01_稿件内有剪辑稿、两版 SRT 和全片镜头表。镜头表按横版时间计，单位为秒。
- 03_封面文件内保留封面源稿和竖版首帧。
- 05_过程素材内有原片、剪辑底片、混音、逐词时间、原片逐帧映射和切点。
- 分镜目录保留任务、选稿理由、源帧、SVG 和制作时序。待制作是分镜引用的固定目录名，内含已经渲染的画面。
- 验收目录保留实轨、首中尾、逐镜抽帧与横竖同看短片。
- ChatCut 的 01 时间线可调整切点和字幕。04、05 为合成后整片，图层调整请使用分镜源文件和重导脚本。

## 在本机重导

从工作区根目录执行以下命令。需要本机字体与工作区运行环境，使用现存剪辑底片、混音和已经渲染的画面。输出写到脚本所在目录，保留交付成片。末尾加空格和秒数可只检查指定时刻的构图。

```sh
./run python "{(z/'重导.py').relative_to(ROOT)}" h
./run python "{(z/'重导.py').relative_to(ROOT)}" v
```
"""
 (p/'00_作品说明.md').write_text(doc)
