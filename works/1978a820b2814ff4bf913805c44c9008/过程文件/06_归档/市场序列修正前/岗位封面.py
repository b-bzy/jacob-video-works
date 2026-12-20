"""从工作区运行，使用本项目的三栏排版与 Jacob-cover 的画布、主题、窗口及人物安全区。"""
from pathlib import Path
import sys,subprocess as sp,os,json
p=Path(__file__).resolve().parent
root=Path.cwd()/'jacob-cover'
sys.path[:0]=[str(root),str(root/'tools')]
import layout,board_content
from PIL import Image
os.environ.setdefault('NODE_PATH',str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules'))
def roles(src,size,products,font_path,fill,safe_width=None,*args):
 w,h=size; safe=min(w,safe_width or w)
 assert len(products)==1 and products[0]['file']=='xiaohongshu.png'
 logo=root/'brand-logos'/products[0]['file']
 stem=p/('岗位三栏_'+str(w))
 sp.run(['node',p/'岗位面板.cjs',str(w),str(h),str(safe),logo,stem],check=True)
 return Image.open(stem.with_suffix('.png')).convert('RGBA')
board_content.compose=roles
cfg=json.loads((p/'默认排版/config.json').read_text())
cfg['output_dir']=str(p)
cfg['board']['header']='B端岗位地图 · 三类分工'
cfg['board']['content']['rows']=[['市场','销售 · 售前 · 运营'],['产研','产品 · 研发 · 算法'],['职能','法务 · 财务 · 人力']]
cfg['project_layout']={'entry':'岗位封面.py','source':'岗位面板.cjs','examples':['02:14 小红书笔记这种内容运营','05:42 法务、财务、税务、人力']}
cfg['portrait']={'scale':0.35,'x_off':0.004}
cfg['title_cap_px']=155
f=p/'config.json';f.write_text(json.dumps(cfg,ensure_ascii=False,indent=2))
sys.argv=[sys.argv[0],str(f)]
layout.main()
