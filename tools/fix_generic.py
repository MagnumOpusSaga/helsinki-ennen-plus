import json,re,sys,math,hashlib,collections
p=sys.argv[1]
db=json.load(open(p))
def key(r): return (round(r['la'],4),round(r['lo'],4))
c=collections.Counter(key(r) for r in db if r.get('la') is not None and not r.get('g'))
gen={k for k,v in c.items() if v>=12}
def h(id,n):
    return int(hashlib.sha1((id+n).encode()).hexdigest()[:8],16)/0xffffffff
HEL=lambda r:abs(r['la']-60.17)<0.06 and abs(r['lo']-24.94)<0.12
RULES=[(r'Korkeasaar|karhulinn|Högholmen|jääkarhu',60.1745,24.9845,.0012),
(r'Suomenlinn|Sveaborg',60.1450,24.9880,.002),
(r'velodrom',60.1893,24.9280,.0006),
(r'Olympiastadion|Olympiastadium|Stadion',60.1874,24.9273,.0008),
(r'rautatiease|järnvägsstation|Centralstation|Järnvägsstation',60.1719,24.9414,.0008),
(r'Senaatintori|Tuomiokirkko|Domkyrkan|Senatstorget|Senaatin',60.1703,24.9524,.0008),
(r'Kauppator|Salutorg|Kauppahalli|Market Square',60.1674,24.9528,.0008),
(r'Esplanad',60.1676,24.9488,.0008),
(r'Eduskuntatalo|Riksdagshus',60.1725,24.9333,.0005),
(r'Hietalahti|Sandviken',60.1620,24.9293,.001),
(r'Kaivopuisto|Brunnsparken',60.1555,24.9590,.001),
(r'Eläintarha|Djurgården',60.1890,24.9360,.002),
(r'Seurasaari|Fölisön',60.1840,24.8840,.002),
(r'Töölönlahti|Tölöviken',60.1770,24.9390,.001),
(r'Katajanok|Skatudden',60.1670,24.9690,.0018),
(r'Nyländska Jaktklubb|NJK|Jaktklubb',60.1545,24.9585,.0008),
(r'mereltä|merenpuolelta|merellä|merestä|från havet|från sjön|Helsingin satamasta|merinäkymä|merimaisema|sjöfront',60.1560,24.9680,.009),
]
n=m=0
for r in db:
    if r.get('la') is None or r.get('g'): continue
    if key(r) not in gen: continue
    t=r['t']+' '+' '.join(r.get('s',[]))
    la,lo,rad=None,None,None
    if HEL(r):
        for pat,a,b,rr in RULES:
            if re.search(pat,t,re.I): la,lo,rad=a,b,rr;break
    if la is None:
        la,lo=r['la'],r['lo']; rad=.0015 if key(r)==(60.1748,24.9842) else .006
        if key(r)==(60.1748,24.9842): la,lo=60.1745,24.9845
    else: m+=1
    ang=h(r['id'],'a')*6.2832; d=rad*math.sqrt(h(r['id'],'r'))
    r['la']=round(la+d*math.cos(ang),5); r['lo']=round(lo+d*2*math.sin(ang),5); r['g']=1; n+=1
json.dump(db,open(p,'w'),ensure_ascii=False,separators=(',',':'))
print(len(gen),'pistettä',n,'siirretty',m,'säännöllä')
