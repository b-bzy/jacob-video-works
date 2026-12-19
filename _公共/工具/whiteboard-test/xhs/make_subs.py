#!/usr/bin/env python3
"""把 SRT 烧成透明台词帧序列（12fps），供 ffmpeg 叠加到台词带。"""
import re, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W,H = 1080,150
FPS = 12
DARK=(36,28,24); TXT=(250,244,232)
FONT_PATH=None
for _p in ["/System/Library/Fonts/Hiragino Sans GB.ttc","/System/Library/Fonts/Supplemental/Songti.ttc"]:
    try:
        ImageFont.truetype(_p, 20); FONT_PATH=_p; break
    except Exception: continue
def F(sz):
    return ImageFont.truetype(FONT_PATH, sz) if FONT_PATH else ImageFont.load_default()
def parse(srt):
    txt=Path(srt).read_text(encoding="utf-8-sig")
    out=[]
    for b in re.split(r"\n\s*\n", txt.strip()):
        lines=b.split("\n")
        if len(lines)<3: continue
        m=re.match(r"(\d+):(\d+):(\d+),(\d+)\s*-->\s*(\d+):(\d+):(\d+),(\d+)", lines[1])
        if not m: continue
        a=int(m[1])*3600+int(m[2])*60+int(m[3])+int(m[4])/1000
        e=int(m[5])*3600+int(m[6])*60+int(m[7])+int(m[8])/1000
        out.append((a,e," ".join(x.strip() for x in lines[2:])))
    return out
def main(srt, dur, outdir):
    cues=parse(srt); od=Path(outdir); od.mkdir(exist_ok=True)
    font=F(72); n=int(dur*FPS)+1
    for i in range(n):
        t=i/FPS
        im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
        cur=next((c for c in cues if c[0]-0.05<=t<c[1]), None)
        if cur:
            txt=cur[2]
            # 按像素宽度选字号与断行：最多两行、每行 ≤ 1000px
            fs=72; lines=None
            while fs>=46:
                f=ImageFont.truetype(FONT_PATH,fs)
                if d.textlength(txt,font=f)<=1000: lines=[txt]; break
                # 找最接近中点的断点
                best=None
                for cut in range(len(txt)//2-6, len(txt)//2+7):
                    if 0<cut<len(txt):
                        a,b=txt[:cut],txt[cut:]
                        if d.textlength(a,font=f)<=1000 and d.textlength(b,font=f)<=1000:
                            best=(a,b); break
                if best: lines=list(best); break
                fs-=6
            if lines is None:
                f=ImageFont.truetype(FONT_PATH,46)
                lines=[txt[:len(txt)//2], txt[len(txt)//2:]]
            font=f
            d.rounded_rectangle([0,6,W-1,H-6],radius=18,fill=DARK+(235,))
            lh=int(fs*1.25)
            total=lh*len(lines)
            y0=(H-total)//2
            for i,ln in enumerate(lines):
                tw=d.textlength(ln,font=font)
                d.text(((W-tw)//2, y0+i*lh), ln, font=font, fill=TXT)
        im.save(od/f"f{i:04d}.png")
    print("frames:", n, "cues:", len(cues))
if __name__=="__main__":
    main(sys.argv[1], float(sys.argv[2]), sys.argv[3])
