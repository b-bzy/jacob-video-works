from projects import *
import traceback
c=ChatCut()
for i in (1,2):
 try:
    d,data,name,b=info(i);p=read(d/'cc-project.json');q=read(d/'plan.json');pid=p['projectId'];tid=p['timelineId']
    v=dict(projectId=pid,timelineId=tid);aid=read(d/'cc-source.json')['results'][0]['assetId']
    once(c,d,'name','manage_timelines',dict(**v,action='update',name='01 口播剪辑 · 可改切点与字幕'))
    adds=[dict(type='video',assetId=aid,startFrame=r['frame'],sourceIn=round(r['src']*1000000),durationFrames=r['n'],playbackRate=r['rate'],trackId='V1') for r in q['clips']]
    if not (d/'cc-edits.json').exists():
        t=c.call('edit_item',dict(**v,adds=adds,validateOnly=True));print('validation',str(t)[:260],flush=True)
        if 'failed' in str(t)[:85]:continue
        once(c,d,'edits','edit_item',dict(**v,adds=adds))
    once(c,d,'smooth','smooth_audio',dict(**v,crossfadeDurationFrames=2,fadeDurationFrames=1))
    s=(b/'01_稿件'/(name+'.srt')).read_text()
    once(c,d,'subs','edit_captions',dict(**v,action='import_subtitles',subtitleContent=s))
    once(c,d,'check','validate_project',dict(projectId=pid))
 except Exception as e:traceback.print_exc()
c.close()
