#!/usr/bin/env python3
"""按线稿自动划区：列向聚类 → 3~4 个区域 → 绑定幕内字幕时序。"""
import json, sys
from pathlib import Path
import numpy as np, cv2

def clusters(im, gap_min=60):
    h, w = im.shape[:2]
    patch = np.concatenate([im[10:30,10:30].reshape(-1,3), im[10:30,-30:-10].reshape(-1,3),
                            im[-30:-10,10:30].reshape(-1,3), im[-30:-10,-30:-10].reshape(-1,3)])
    bg = np.median(patch, axis=0)
    mask = (np.abs(im.astype(np.int16)-bg.astype(np.int16)).sum(axis=2) > 40).astype(np.uint8)
    cols = mask.sum(axis=0); thr = max(3, h*0.004)
    runs=[]; s=None
    for x in range(w):
        on = cols[x] > thr
        if on and s is None: s = x
        elif not on and s is not None: runs.append((s,x-1)); s=None
    if s is not None: runs.append((s,w-1))
    merged=[]
    for a,b in runs:
        if merged and a-merged[-1][1] < gap_min: merged[-1]=(merged[-1][0],b)
        else: merged.append((a,b))
    out=[]
    for a,b in merged:
        ys=np.where(mask[:,a:b+1].sum(axis=1)>0)[0]
        out.append([a, ys.min(), b, ys.max()])
    return out, (w,h)

def main(scenes_json):
    sc=json.load(open(scenes_json))
    for s in sc:
        p=Path(f"{s['id']}.png")
        if not p.exists(): print("skip", p); continue
        im=cv2.imread(str(p))
        groups,(w,h)=clusters(im)
        # 太窄的碎块并到最近的邻居
        merged=[]
        for g in groups:
            if merged and (g[0]-merged[-1][2] < 80 or (g[2]-g[0]) < 90):
                merged[-1]=[merged[-1][0], min(merged[-1][1],g[1]), g[2], max(merged[-1][3],g[3])]
            else: merged.append(g[:])
        # 区域少于 3 个时，把最宽的一块沿 x 对半拆开，保证有一段从左到右的推进
        while len(merged)<3:
            i=max(range(len(merged)), key=lambda k: merged[k][2]-merged[k][0])
            x0,y0,x1,y1=merged[i]; mid=(x0+x1)//2
            merged[i]=[x0,y0,mid,y1]; merged.insert(i+1,[mid-10,y0,x1,y1])
        if len(merged)>4:  # 合并最窄的相邻两块
            while len(merged)>4:
                i=min(range(len(merged)-1), key=lambda i: merged[i+1][0]-merged[i][2])
                merged[i]=[merged[i][0], min(merged[i][1],merged[i+1][1]), merged[i+1][2], max(merged[i][3],merged[i+1][3])]
                del merged[i+1]
        dur=int((s['tOut']-s['tIn'])*1000)
        n=len(merged); pad=18
        els=[]
        for i,(x0,y0,x1,y1) in enumerate(merged):
            rx=max(0,x0-pad); ry=max(0,y0-pad)
            rw=min(w-rx, x1-x0+2*pad); rh=min(h-ry, y1-y0+2*pad)
            seg=dur//n
            start=200+i*seg
            els.append({"id":f"part{i+1}","label":f"第 {i+1} 组","sequence":i+1,
                "narrativeRole":["场景铺垫","主体","动作变化","结果"][min(i,3)],
                "subtitle":s['idea'],"type":"element",
                "region":{"x":int(rx),"y":int(ry),"width":int(rw),"height":int(rh)},
                "reveal":{"direction":"left_to_right" if (x1-x0)>1.6*(y1-y0) else "top_to_bottom",
                          "startMs":start,"durationMs":max(1200,seg-200),"maskPaddingPx":20,
                          "protectedRegions":[]},
                "handPath":{"start":[int(rx+20),int(ry+20)],"end":[int(rx+rw-20),int(ry+rh-20)],"easing":"easeInOut"}})
        ann={"sceneId":s['id'],"canvas":{"width":w,"height":h},
             "storyBasis":s['idea'],"sceneDurationMs":dur,"elements":els}
        Path(f"{s['id']}.annotation.json").write_text(json.dumps(ann,ensure_ascii=False,indent=1))
        print(f"{s['id']}: {n} 区 {dur/1000:.1f}s ->", [(e['region']['x'],e['region']['width']) for e in els])
if __name__=="__main__":
    main(sys.argv[1])
