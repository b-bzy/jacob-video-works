"""./run python 实剪_1220/工作文件/ingest.py <zip>"""
from pathlib import Path as P
import zipfile,sys,subprocess as sp,os,json,shutil,concurrent.futures,hashlib,zlib
base=P(__file__).resolve().parents[1]; root=base.parent
source=P(sys.argv[1]).resolve(strict=True)
dst=base/'原片';dst.mkdir(exist_ok=True)
def pretty(p,o): p.write_text(json.dumps(o,ensure_ascii=False,indent=2))
def decode(m):
    if m.flag_bits&2048: return m.filename
    for enc in ['utf8','gb18030','cp437']:
        try:return m.filename.encode('cp437').decode(enc)
        except UnicodeError:pass
with zipfile.ZipFile(source) as archive:
    video=[];inv=[]
    for m in archive.infolist():
        path=P(decode(m));print(path, m.file_size,flush=True)
        if m.is_dir() or '__MACOSX' in path.parts or path.name.startswith('.'): continue
        inv.append(dict(path=str(path),size=m.file_size,crc=hex(m.CRC)))
        if path.suffix.lower() not in ['.mov','.mp4','.m4v','.mkv','.webm','.avi','.mts','.srt','.vtt','.txt','.md','.excalidraw']:continue
        d=dst/path.name
        if d.exists():
            assert d.stat().st_size==m.file_size and zlib.crc32(d.read_bytes())==m.CRC
        else:
            assert m.file_size<12*1024**3
            with archive.open(m) as f,d.with_suffix(d.suffix+'.partial').open('wb') as w:shutil.copyfileobj(f,w)
            os.rename(w.name,d)
        if path.suffix.lower() in ['.mov','.mp4','.m4v','.mkv','.webm','.avi','.mts']: video.append(d)
    pretty(dst/'压缩包清单.json',inv)
def prep(kv):
    i,v=kv; d=base/'工作文件'/str(i);d.mkdir(exist_ok=True)
    info=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration:stream=codec_type,width,height,avg_frame_rate,codec_name,channels,sample_rate:stream_side_data=rotation','-of','json',v]))
    print(i,v,info,flush=True); pretty(d/'info.json',dict(path=str(v),**info))
    sp.run(['ffmpeg','-loglevel','error','-y','-i',v,'-map','0:a:0','-ac','1','-ar','16000',d/'voice.wav'],check=True)
    if not (d/'审片').exists(): sp.run([sys.executable,root/'prepare.py',v,'--out',d/'审片'],check=True)
    with (d/'静音.txt').open('w') as o:sp.run(['bash',root/'jacob-cut/scripts/audit_silence.sh',v],stdout=o,check=True)
with concurrent.futures.ThreadPoolExecutor(2) as pool:list(pool.map(prep,enumerate(sorted(video),1)))
