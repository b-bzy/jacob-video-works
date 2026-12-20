from common import *
i=int(sys.argv[1])
q,name,orig,base,d=project(i)
p=d/'验收'
args=['ffmpeg','-y','-v','error']
points=[(61.86667,9.33333),(202.2,11.4),(305.966667,9.2666667)]if i==1 else [(3.36667,6.53333),(130.1,8.73333),(138.83333,10.5),(269,11.166667)]
blocks=[];outs=''
for k,(t,n) in enumerate(points):
 for v in [False,True]:
  args+=['-threads','2','-ss',str(t+int(v)/30),'-t',str(n),'-i',target(i,v)]
 blocks+=[f'[{k*2}:v]setpts=PTS-STARTPTS,scale=1280:720:flags=lanczos,pad=1280:800:0:40:color=0x111514[h{k}]',f'[{k*2+1}:v]setpts=PTS-STARTPTS,scale=450:800:flags=lanczos,pad=466:800:16:0:color=0x111514[v{k}]',f'[h{k}][v{k}]hstack=inputs=2:shortest=1[hv{k}]',f'[{k*2}:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={n-.022}:d=0.022[a{k}]']
 outs+=f'[hv{k}][a{k}]'
blocks+=[outs+f'concat=n={len(points)}:v=1:a=1[v][a]']
sp.run(args+['-filter_complex_threads','3','-filter_complex',';'.join(blocks),'-map','[v]','-map','[a]','-map_chapters','-1','-c:v','libx264','-preset','veryfast','-threads','4','-crf','16','-c:a','aac','-b:a','160k','-movflags','faststart',p/'横竖同看.mp4'],check=True)
