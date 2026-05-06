import random, os

def sample(results,n=20):
    s=random.sample(results,min(n,len(results)))
    for path,cat,conf in s:
        safe_name = os.path.basename(path).encode("utf-8", errors="replace").decode("utf-8")
        print(safe_name, cat, conf)