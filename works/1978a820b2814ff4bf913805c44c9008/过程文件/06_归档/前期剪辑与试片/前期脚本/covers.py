from projects import *
import subprocess as sp, shutil
root=P('../../jacob-cover').resolve()
def run(i):
 d,data,name,b=info(i);z=b/'05_过程素材/01_封面迭代';sty=(d/'style').read_text();form=b/'03_封面文件';bg=z/'场景';bg.mkdir(exist_ok=True)
 shutil.copy(d/'bg.png',z/'ImageGen.png');(z/'提示词.txt').write_text(read(P('prompts.json'))[i-1])
 for a,w,h in [('3x4',960,1280),('4x3',1280,960),('16x9',2048,1152)]:
    sp.run(['ffmpeg','-v','error','-y','-i',d/'bg.png','-vf',f'scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}:iw-ow:ih-oh',bg/f'bg-{a}.png'],check=True)
 if i==1:
    title=['B端科技公司','有哪些岗位？']
    board=dict(type='diagram',shape='roles',header='三类团队，各自负责什么？',content=dict(root='岗位',rows=[['市场','卖产品'],['产研','做产品'],['职能','做支持']]))
 else:
    title=['AI做自媒体','一周发了4篇']
    board=dict(type='diagram',shape='hours',header='每篇制作时间，从 30 小时到 3 小时',content=dict(rows=[['第一篇',30],['第二篇',8],['第三篇',4],['第四篇',3]]))
 cfg=dict(video=data['path'],style=sty,scene=str(bg),title=title,title_raw=''.join(title),title_source='draft',portrait=dict(scale=(.39 if i==1 else .306),pos='br',x_off=(-.024 if i==1 else .004)),board=board,icons=[],aspects=['4x3','3x4','16x9'],output_dir=str(z))
 f=z/'config.json';save(f,cfg)
 with (z/'版式校验.txt').open('w') as check:
    for script in [root/'layout.py',root/'tools/board_check.py']:
        sp.run([sys.executable,script,f],check=True,stdout=check)
 for x,y in [('4x3','B站'),('3x4','小红书抖音'),('16x9','视频号快手YouTube')]:
    shutil.copy(z/f'正式封面_{x}.png',form/f'封面_{y}_{x}.png')
 sp.run(['ffmpeg','-y','-v','error','-i',z/'正式封面_3x4.png','-i',bg/'bg-3x4.png','-filter_complex','[1]scale=1080:1920,boxblur=15[under];[0]scale=1080:1440[fg];[under][fg]overlay=0:240','-frames:v','1',form/'封面_首帧_1080x1920_小红书抖音.png'],check=True)
 sp.run(['ffmpeg','-v','error','-y','-i',z/'正式封面_3x4.png','-i',z/'正式封面_4x3.png','-i',z/'正式封面_16x9.png','-filter_complex','[0]scale=408:544[a];[1]scale=416:312[b];[2]scale=416:232[c];[b][c]vstack[v];[a][v]hstack',d/'covers.png'],check=True)
for i in [1,2]:run(i)
