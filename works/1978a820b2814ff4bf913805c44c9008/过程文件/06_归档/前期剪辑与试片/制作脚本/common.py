from pathlib import Path
import os,sys,json,hashlib,subprocess as sp,shutil,math
D=Path(__file__).resolve().parent
W=D.parent
R=W.parent
ROOT=R.parent
OUT=R/'4K交付'
sys.path.insert(0,str(W))
sys.path.insert(0,str(ROOT/'jacob-cut/scripts'))
def read(p):return json.loads(p.read_text())
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def project(i):
 work=W/str(i);t=read(work/'plan.json');name=t['name']
 orig=next(R.glob('*制作中-'+name))
 base=OUT/name;proc=base/'过程文件';d=proc/'05_过程素材'
 for p in [d,proc/'01_稿件',proc/'03_封面文件',d/'验收',d/'分镜',d/'工程',d/'原片']:p.mkdir(parents=True,exist_ok=True)
 return t,name,orig,base,d
def target(i,v):
 t,name,orig,base,d=project(i)
 return base/(name+('_竖屏版.mp4' if v else '_横屏B站版.mp4'))
def info4(i):
 t,name,orig,base,d=project(i)
 return d,read(W/str(i)/'info.json'),name,base
