from common import *
t,name,orig,base,d=project(1)
b=ROOT/'B端岗位·分镜初案'
assert t==read(b/'制作/时间基准.json')
s=d/'分镜'
for f in ['任务.json','分镜.json','任务.lock','确认.json','初案预检.json','线稿复审.md','全片审稿.html','全片审稿.pdf','时间映射.csv','全片镜头表.csv','线稿总览.png']:
 shutil.copy2(b/f,s/f)
for sub in ['线稿','源帧']:shutil.copytree(b/sub,s/sub,dirs_exist_ok=True)
for sub in ['制作','待制作']:(s/sub).mkdir(exist_ok=True)
for f in ['draw.py','plan.py','revise.py','refine.py','notes.py','paths.json','方案.txt','时间基准.json']:
 shutil.copy2(b/'制作'/f,s/'制作'/f)
shutil.copy2(ROOT/'jacob-ink/scripts/ink.cjs',s/'制作/ink.cjs')
source=(b/'制作/render.cjs').read_text().replace("../../jacob-ink/scripts/ink.cjs","./制作/ink.cjs").replace('ann?856:1152,ann?854:648','ann?856:2176,ann?854:1224')
source=source.replace("require('./制作/ink.cjs')","require('./ink.cjs')")
(s/'制作/render.cjs').write_text(source)
sp.run(['node',s/'制作/render.cjs'],env={**os.environ,'NODE_PATH':str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules')},check=True)
from check_plan import verify
print(verify(s/'任务.json',s/'分镜.json',s/'确认.json',True)[2:])
