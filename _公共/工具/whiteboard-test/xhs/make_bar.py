from PIL import Image, ImageDraw, ImageFont
W,H=1080,88
PAPER=(245,235,215); TRACK=(226,216,198); INK=(70,60,50); ACC=(196,178,110)
FP=None
for _p in ["/System/Library/Fonts/Hiragino Sans GB.ttc","/System/Library/Fonts/Supplemental/Songti.ttc"]:
    try:
        ImageFont.truetype(_p,20); FP=_p; break
    except Exception: continue
def F(sz): return ImageFont.truetype(FP,sz)
mods=["①被封","②实测","③三条","④重发","⑤两块","⑥初期","⑦收尾"]
im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
d.rectangle([0,0,W,H],fill=PAPER)
seg=W//len(mods)
for i,m in enumerate(mods):
    x=i*seg
    d.rectangle([x+6,18,x+seg-6,40],fill=TRACK)
    d.text((x+12,20),m,font=F(19),fill=INK)
    if i: d.line([(x,14),(x,44)],fill=(206,194,175),width=1)
d.rectangle([0,78,W,88],fill=TRACK)
im.save("bar_labels.png"); print("bar ok")
