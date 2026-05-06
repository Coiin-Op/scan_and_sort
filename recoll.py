import subprocess,json
from config import RECOLLQ

def fetch(limit=1000):
    cmd=[RECOLLQ,"-F","json","-n",str(limit),"mime:text"]
    r=subprocess.run(cmd,capture_output=True,text=True,errors="ignore")
    try:data=json.loads(r.stdout)
    except:return []
    docs=[]
    for d in data:
        url=d.get("url","")
        path=url.replace("file:///","") if url.startswith("file:///") else url
        docs.append({"path":path,"title":d.get("title","")})
    return docs
