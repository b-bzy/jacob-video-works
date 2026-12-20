from common import *
from PIL import Image,ImageChops
skill=ROOT/'jacob-cover'
sheet=Image.new('RGB',(1390,830),'#ece6db')
for i in [1,2]:
 q,name,orig,base,d=project(i)
 out=d.parent/'03_封面文件'
 title,header=('B端科技公司|有哪些岗位？','岗位地图 · 销售和售前') if i==1 else ('AI做自媒体|一周发了4篇','第一周 · 全网成绩单')
 fn=out/'config.json';sty=(W/str(i)/'style').read_text().strip()
 args=[sys.executable,skill/'tools/script_mode.py','--local','--video',q['src'],'--style',sty,'--scene','default','--subtitle',d.parent/'01_稿件'/(name+'.srt'),'--title',title,'--title-source','draft','--header',header,'--ocr','required','--board-type','evidence','--work-dir',out/'取证','--output-dir',out,'--config-out',fn]
 if i==1:args+=['--no-icons','--evidence-at','4','--evidence-box','0.08,0.342,0.64,0.205']
 with (out/'运行.txt').open('w') as file:
  sp.run(args,stdout=file,stderr=sp.STDOUT,check=True)
  cfg=read(fn)
  assert cfg['board']['type']=='evidence'
  meta=read(Path(cfg['board']['source']))
  assert meta['video']==q['src'] and meta['ocr']['status']=='ok'
  assert ImageChops.difference(Image.open(meta['selected']).crop(tuple(meta['box_px'])),Image.open(meta['raw_evidence'])).getbbox() is None
  print(name,cfg['board'].get('outcomes'),cfg['board'].get('products'),meta['ts'],flush=True)
  sp.run([sys.executable,skill/'tools/board_check.py',fn],stdout=file,stderr=sp.STDOUT,check=True)
 for j,key in enumerate(['4x3','3x4','16x9']):
  path=out/f'正式封面_{key}.png'
  dest=next(base.glob(f'封面*_{key}.png'))
  shutil.copy2(path,dest)
  im=Image.open(path);im.thumbnail([(530,400),(300,400),(530,400)][j])
  sheet.paste(im,([4,540,849][j],(i-1)*416+4))
 sp.run(['ffmpeg','-v','error','-y','-i',out/'正式封面_3x4.png','-filter_complex','[0]split[fg][bg];[bg]scale=2160:3840:flags=lanczos,boxblur=36[base];[fg]scale=2160:2880:flags=lanczos[src];[base][src]overlay=0:480','-frames:v','1',out/'首帧_4K.png'],check=True)
sheet.save(D/'cover-preview.jpg',quality=94)
