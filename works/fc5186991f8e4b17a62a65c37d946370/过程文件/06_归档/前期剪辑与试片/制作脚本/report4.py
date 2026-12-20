from common import *
for i in (1,2):
 q,name,orig,base,d=project(i)
 a=d/'验收';e=d/'工程'
 checks=[read(a/(key+'.json'))for key in ['横屏','竖屏']]
 valid=read(e/'工程校验.json')
 assert valid['status']=='valid' and not valid['issues']
 assert all(r['ok'] for r in checks)
 text=f"""# {name} · 成片检查

两版均完成全帧解码。逐帧检查时按宽高各缩至 1/8 检测画面变化，每 6 帧检查一次亮度。已核对分镜时序、音视频时长、章节数和竖屏首帧，人工抽看开头、中间与结尾。静音检测以低于 −30 dB 持续至少 0.3 秒为阈值。检测结果不能代替逐句校对。

| 文件 | 画幅 | 帧数 | 时长（秒） | 综合响度（LUFS） | 真峰值（dBTP） | 静音段 | 新增画面占比 |
|---|---|---|---|---|---|---|---|
"""
 for r in checks:
  assert r['sha256']==sha(base/r['file'])
  text+=f"|{r['file']}|{r['width']} × {r['height']}|{r['frameCount']}|{r['seconds']:.3f}|{r['lufs']}|{r['peak']}|{len(r['silences'])}|{r['added']}%|\n"
  x=read(e/('横屏' if r['width']==3840 else '竖屏').__add__('成片.json'))['adds'][0]
  assert x['durationFrames']==r['frameCount'] and x['startFrame']==0 and x['layout']['canvas']==dict(width=r['width'],height=r['height'])
 text+="""
新增画面按实际入点和出点统计，含线稿和局部放大，不计原片批注与静态标题。ChatCut 工程结构校验通过。以下 SHA-256 用于识别本次成片。

"""
 for r in checks:text+=f"- {r['file']}  `{r['sha256']}`\n"
 (a/'验收报告.md').write_text(text)
 print(text.splitlines()[6:8])
