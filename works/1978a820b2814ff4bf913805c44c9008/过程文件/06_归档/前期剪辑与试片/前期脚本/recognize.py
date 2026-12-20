from pathlib import Path as P
import os,sys,wave,re,json,time
R=P(__file__).resolve().parent
os.chdir(R)
sys.path.insert(0,str(R/'local'))
import numpy as np,sherpa_onnx as so
model=so.OfflineRecognizer.from_paraformer(paraformer='model.int8.onnx',tokens='tokens.txt',num_threads=4)
def recognize(n):
 p=R/str(n)
 offset=[0,.014792,.002687][n]
 with wave.open(str(p/'voice.wav')) as w: x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768.
 silences=[tuple(map(float,v)) for v in re.findall('silence_start: ([.0-9]+)\nsilence_end: ([.0-9]+)',(p/'审片/停顿候选.txt').read_text())]
 begin=0;end=len(x)/16000+offset;res=[]; t0=time.time()
 while begin<end-.01:
    options=[(a+b)/2 for a,b in silences if begin+7<(a+b)/2<begin+21]
    if end-begin<22:stop=end
    elif options: stop=min(options,key=lambda q:abs(q-begin-15))
    else:
        i=round((begin+12-offset)*16000);stop=begin+12+np.argmin((x[i:i+128000].reshape(-1,800)**2).sum(1))*.05+.025
    stream=model.create_stream()
    segment=x[max(0,round((begin-offset)*16000)):round((stop-offset)*16000)]
    stream.accept_waveform(16000,np.pad(segment,(3200,4800)))
    model.decode_stream(stream)
    r=stream.result
    toks=r.tokens; ts=[round(begin+t-.2,3) for t in r.timestamps]
    row=dict(start=round(begin,3),end=round(stop,3),text=r.text,tokens=toks,times=ts)
    res.append(row)
    (p/'asr.json').write_text(json.dumps(res,ensure_ascii=False))
    print(n,round(begin,1),len(toks),len(ts),r.text,flush=True)
    begin=stop
 (p/'asr.txt').write_text('\n'.join(f"{z['start']:06.1f} {z['text']}" for z in res))
 print('time',time.time()-t0)
for n in [1,2]: recognize(n)
