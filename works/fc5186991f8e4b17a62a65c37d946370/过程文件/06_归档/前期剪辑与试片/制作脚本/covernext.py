from common import *
skill=ROOT/'jacob-cover'
for i in map(int,sys.argv[1:]):
 q,name,orig,base,d=project(i);old=d.parent/'03_封面文件';out=old/'新版面板';out.mkdir(exist_ok=True)
 src=read(old/'config.json');sub=d.parent/'01_稿件'/'剪辑稿.md'
 title='|'.join(src['title'])
 fn=out/'config.json'; log=out/'运行.txt'
 def run(args,where):
  with (out/where).open('w') as file:
   r=sp.run([sys.executable,*args],stdout=file,stderr=sp.STDOUT)
   if r.returncode:print((out/where).read_text()[-860:]);r.check_returncode()
 run([ROOT/'Jacob风格库/jacob-pipeline/scripts/choose.py','--stage','cover',src['video']],'风格.json')
 c=read(out/'风格.json')['cover']; print(name,c['style'],c['scene'],flush=True)
 run([skill/'tools/agent_scene.py',c['style'],sub,'--title',title],'稿件分析.json')
 print(str(read(out/'稿件分析.json')['product_candidates'])[:760],flush=True)
 args=[skill/'tools/script_mode.py','--local','--video',src['video'],'--style',c['style'],'--scene',c['scene'],'--subtitle',sub,'--title',title,'--title-source',src['title_source'],'--work-dir',out/'取证','--output-dir',out,'--config-out',fn]
 if i==1:
  analysis=dict(board=dict(type='diagram',shape='roles',header='三类岗位，各自负责什么？',content=dict(root='岗位',rows=[['市场','销售 · 售前 · 运营'],['产研','产品 · 研发 · 算法'],['职能','法务 · 财务 · 人力']])))
  save(out/'岗位归类.json',analysis);args+=['--analysis-json',out/'岗位归类.json']
 else:args+=['--header','第一周 · 全网与单篇表现','--board-type','evidence','--ocr','required']
 run(args,'运行.txt')
 run([skill/'tools/board_check.py',fn],'白板校验.txt')
 print(read(fn)['board'].get('products'),flush=True)
