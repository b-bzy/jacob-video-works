#!/bin/bash
set -e
KEY="${SENSITIME_API_KEY:?}"
cd "$(dirname "$0")"
python3 - <<'PY'
import json,subprocess,time
sc=json.load(open('scenes.json'))
for s in sc:
    req=json.dumps({"model":"sensenova-u1-pro","prompt":s["prompt"],"size":"2048x1152"})
    open('/tmp/req_one.json','w').write(req)
    t0=time.time()
    r=subprocess.run(["curl","-s","--max-time","240","-X","POST",
        "https://token.sensetime.com/api/v1/images/generations",
        "-H",f"Authorization: Bearer {__import__('os').environ['SENSITIME_API_KEY']}",
        "-H","Content-Type: application/json","--data","@/tmp/req_one.json"],capture_output=True,text=True)
    d=json.loads(r.stdout)
    url=d["data"][0]["url"]
    subprocess.run(["curl","-s","--max-time","120","-o",f"{s['id']}.png",url],check=True)
    print(s["id"],"%.0fs"%(time.time()-t0),flush=True)
PY
