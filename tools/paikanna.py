#!/usr/bin/env python3
"""Suomi ennen: paikannuskone (offline, Python).
Paikantaa kuvat, joilla on vain likimääräinen (g=1) paikka, otsikon ja asiasanojen katu- ja paikannimistä
OSM Nominatimilla. Tulokset tallennetaan geocache.json:iin (haku tehdään kullekin nimelle vain kerran)
ja kirjoitetaan records.json:iin (g=2: paikka otsikon nimestä, pysyvä).
Käyttö: python3 paikanna.py records.json geocache.json [max_hakuja] [aikaraja_s]
Nominatimin käyttösääntö: 1 haku/s, oma User-Agent."""
import json,re,sys,time,math,hashlib,subprocess,urllib.parse
REC,CACHE=sys.argv[1],sys.argv[2]
MAXQ=int(sys.argv[3]) if len(sys.argv)>3 else 100; TMAX=float(sys.argv[4]) if len(sys.argv)>4 else 150
UA='suomiennen-paikanna/1.0 (suomiennen.fi)'
SUF=[('kadulla','katu'),('kadulta','katu'),('kadulle','katu'),('kadun','katu'),('katua','katu'),('kadut','katu'),
('tiellä','tie'),('tieltä','tie'),('tielle','tie'),('tien','tie'),('kujalla','kuja'),('kujan','kuja'),
('torilla','tori'),('torilta','tori'),('torille','tori'),('torin','tori'),('sillalla','silta'),('sillan','silta'),
('puistossa','puisto'),('puiston','puisto'),('puistoa','puisto'),('aukiolla','aukio'),('aukion','aukio'),
('esplanadilla','esplanadi'),('esplanadin','esplanadi'),('bulevardilla','bulevardi'),('bulevardin','bulevardi'),
('rannassa','ranta'),('rannan','ranta'),('polulla','polku'),('polun','polku'),('kentällä','kenttä'),('kentän','kenttä'),
('esplanadille','esplanadi'),('kirkossa','kirkko'),('kirkon','kirkko'),('satamassa','satama'),('sataman','satama'),('kadulla','katu')]
STEM=re.compile(r"\b([A-ZÅÄÖ][\wåäöÅÄÖ\-]*(?:katu|kadu\w*|kuja|kujan|tie|tien|tori|torin|silta|sillan|puisto|puiston|aukio|aukion|esplanadi\w*|bulevardi\w*|ranta|rannan|polku|kenttä|kentän|kirkko|kirkon|satama|sataman|gatan|vägen|torget|parken|bron|allén|stranden|kyrkan|hamnen)\b)")
CITYNAMES=set()
BORING=set('Helsinki Helsingfors Suomi Finland Sverige Ruotsi Venäjä Tampere Turku Näkymä Panoraama Vuonna Kuvassa Kuvattuna Ulkokuva Sisäkuva Taustalla Etualalla Vasemmalla Oikealla Kadun Kadulla Kaupungin Kaupunki Rakennus Rakennukset Talvisota Jatkosota Kesäpäivä Talvipäivä Joulukuu Tammikuu Helmikuu Maaliskuu Huhtikuu Toukokuu Kesäkuu Heinäkuu Elokuu Syyskuu Lokakuu Marraskuu Sommar Vinter Uudenmaan Pirkanmaa Varsinais Museovirasto Valokuva Valokuvaaja Tuntematon Ihmisiä Lapsia Miehiä Naisia Henkilöt'.split())
STOP={'Rautatie','Katu','Tie','Tori','Puisto','Silta','Satama','Ranta','Kirkko','Kuja','Polku','Kenttä','Aukio','Puistotie','Valtatie','Kantatie','Rautatientie'}
def norm(w):
    for a,b in SUF:
        if w.endswith(a): return w[:-len(a)]+b
    return w
def cands(r):
    t=r['t']+' . '+' . '.join(r.get('s',[]))
    t=re.sub(r'^(SLS|ÖTA|ota|SLSA)[^ ]* [\d_.:a-z]*\s*','',t)
    out=[]
    for m in STEM.finditer(t):
        w=norm(m.group(1))
        if w in STOP or len(w)<7: continue
        if w not in out: out.append(w)
    cityset=CITYNAMES
    for x in r.get('s',[]):
        m=re.match(r'^([A-ZÅÄÖ][\wåäö\-]+) ([A-ZÅÄÖ][\wåäö\-]+)$',x.strip())
        if m and m.group(2) in cityset and m.group(1)!=m.group(2) and m.group(1) not in cityset:
            w=m.group(1)
            if w not in out: out.append(w)
    if len(out)<2:
        body=re.sub(r'^(SLS|ÖTA|ota|SLSA)[^ ]* [\d_.:a-z]*\s*','',r['t'])
        words=re.findall(r"(?<![.!?] )(?<!^)\b([A-ZÅÄÖ][a-zåäöéèü\-]{5,})\b",body)
        for w in words:
            if w in BORING or w in CITYNAMES or w in out: continue
            out.append('?'+w)
            if len(out)>=3: break
    return out[:3]
def city(r,C):
    best=min(C,key=lambda c:(c[1]-r['la'])**2+((c[2]-r['lo'])*.5)**2)
    return best
def nom(q,la,lo,d):
    u='https://nominatim.openstreetmap.org/search?format=jsonv2&limit=1&countrycodes=fi&accept-language=fi&bounded=1&viewbox=%f,%f,%f,%f&q=%s'%(lo-d*2,la+d,lo+d*2,la-d,urllib.parse.quote(q))
    for _ in range(3):
        r=subprocess.run(['curl','-s','-m','25','-A',UA,u],capture_output=True).stdout
        try: j=json.loads(r); return [(float(x['lat']),float(x['lon']),x.get('name') or '') for x in j]
        except Exception: time.sleep(5)
    return None
def main():
    db=json.load(open(REC)); 
    try: cache=json.load(open(CACHE))
    except Exception: cache={}
    C=json.load(open(REC.rsplit('/',1)[0]+'/cities.json')) if False else None
    import os
    cf=os.path.join(os.path.dirname(os.path.abspath(__file__)),'cities.json')
    C=json.load(open(cf)) if os.path.exists(cf) else [["Helsinki",60.17,24.94]]
    CITYNAMES.update(c[0] for c in C)
    t0=time.time();nq=0;hit=0
    for r in db:
        if r.get('g')!=1 or r.get('la') is None: continue
        cs=cands(r)
        if not cs: continue
        c=city(r,C)
        for w in cs:
            t2=w.startswith('?'); w=w.lstrip('?')
            k=('?' if t2 else '')+w+'|'+c[0]
            if k not in cache:
                if nq>=MAXQ or time.time()-t0>TMAX: break
                cache[k]=nom(w+', '+c[0],c[1],c[2],0.12); nq+=1; time.sleep(1.05)
            res=cache.get(k)
            if res and t2 and not (len(res[0])>2 and res[0][2] and res[0][2].lower()[:5]==w.lower()[:5]): res=None
            if res:
                la,lo=res[0][:2]
                if math.hypot(la-r['la'],(lo-r['lo'])*.5)>0.07: res=None; continue
                h=int(hashlib.sha1((r['id']+'j').encode()).hexdigest()[:8],16)/0xffffffff
                h2=int(hashlib.sha1((r['id']+'k').encode()).hexdigest()[:8],16)/0xffffffff
                r['la']=round(la+(h-.5)*.0006,5); r['lo']=round(lo+(h2-.5)*.0012,5); r['g']=2; hit+=1; break
        else: continue
        if nq>=MAXQ or time.time()-t0>TMAX: pass
    json.dump(cache,open(CACHE,'w'),ensure_ascii=False)
    json.dump(db,open(REC,'w'),ensure_ascii=False,separators=(',',':'))
    print('hakuja',nq,'paikannettu',hit,'g=2 yht',sum(1 for r in db if r.get('g')==2))
main()
