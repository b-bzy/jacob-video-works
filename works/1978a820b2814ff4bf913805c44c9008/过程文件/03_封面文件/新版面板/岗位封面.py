"""从工作区运行，使用本项目的三栏排版与 Jacob-cover 的画布、主题、窗口及人物安全区。"""
from pathlib import Path
import sys,subprocess as sp,os,json
p=Path(__file__).resolve().parent
root=Path.cwd()/'jacob-cover'
sys.path[:0]=[str(root),str(root/'tools')]
import layout

os.environ.setdefault('NODE_PATH',str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules'))
cfg=json.loads((p/'config.json').read_text())
cfg['output_dir']=str(p)
cfg['board']['header']='B端岗位地图 · 三类分工'
cfg['board']['content']['rows']=[['市场','销售 · 售前 · 市场 · 运营'],['产研','产品 · 研发 · 算法'],['职能','法务 · 财务 · 人力']]
cfg['project_layout']={'entry':'岗位封面.py','source':'岗位面板.cjs','examples':['市场序列含销售、售前、市场、运营','05:42 法务、财务、税务、人力']}
cfg['portrait']={'scale':0.35,'x_off':0.004}
cfg['title_cap_px']=155
# 保持原三种画幅的人像安全宽度，岗位图直接使用各画幅的完整三栏图。
safe_widths={844: 751, 1638: 1638, 1024: 1024}
cfg['icons']=[]
cfg['board']['products']=[]
cfg['board']['images']={}
for aspect in cfg['aspects']:
 w,h=layout.board_size(aspect)
 bar=int(h*.135)
 stem=p/('岗位三栏_'+str(w))
 sp.run(['node',p/'岗位面板.cjs',str(w),str(h-bar),str(safe_widths[w]),str(bar),stem],check=True)
 cfg['board']['images'][aspect]=str(stem.with_suffix('.png'))
f=p/'config.json';f.write_text(json.dumps(cfg,ensure_ascii=False,indent=2))
sys.argv=[sys.argv[0],str(f)]
layout.main()
