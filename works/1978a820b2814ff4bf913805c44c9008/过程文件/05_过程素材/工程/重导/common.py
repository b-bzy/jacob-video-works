from pathlib import Path
import os,sys,json,subprocess as sp
D=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text())
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2))
def project(i):
 d=D.parents[1];base=d.parents[1]
 return read(d/'plan.json'),base.name,None,base,d
def target(i,v):
 return D/(project(i)[1]+('_竖屏_重导.mp4' if v else '_横屏_重导.mp4'))
