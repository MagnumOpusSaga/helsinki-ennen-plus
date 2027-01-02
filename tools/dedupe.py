import json,sys,os
from PIL import Image
import numpy as np
db=json.load(open(sys.argv[1])); T=sys.argv[2]
def dh(f):
    im=Image.open(T+'/'+f).convert('L').resize((9,8),Image.LANCZOS);a=np.asarray(im,dtype=int)
    if a.std()<8: return None
    return (a[:,1:]>a[:,:-1]).flatten()
H={}
for r in db:
    try: h=dh(r['f'])
    except Exception: h=None
    if h is not None: H[r['id']]=h
ids=list(H);M=np.array([H[i] for i in ids])
par=list(range(len(ids)))
def fd(x):
    while par[x]!=x: par[x]=par[par[x]];x=par[x]
    return x
# bucket by first 16 bits to limit comparisons: use full pairwise in blocks
for i in range(len(ids)):
    d=(M[i+1:]!=M[i]).sum(1)
    for j in np.nonzero(d<=3)[0]:
        a,b=fd(i),fd(i+1+j)
        if a!=b: par[a]=b
G={}
for i in range(len(ids)): G.setdefault(fd(i),[]).append(ids[i])
byid={r['id']:r for r in db}
def score(r):
    s=0
    if r['id'].startswith('hkm.'): s+=3
    if r.get('la') is not None: s+=1
    s+=min(len(r.get('t','')),80)/100
    return s
drop=set();groups=0
for g in G.values():
    if len(g)<2: continue
    groups+=1;g.sort(key=lambda i:-score(byid[i]))
    for i in g[1:]: drop.add(i)
out=[r for r in db if r['id'] not in drop]
for r in db:
    if r['id'] in drop:
        p=T+'/'+r['f']
        if os.path.exists(p): os.remove(p)
json.dump(out,open(sys.argv[1],'w'),ensure_ascii=False,separators=(',',':'))
print('ryhmiä',groups,'poistettu',len(drop),'jäi',len(out))
