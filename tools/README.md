# Suomi ennen: työkalut (Python)

Kaikki paikat ja kuvat ovat valmiina tiedostoissa `data/records.json` ja `data/t/*.webp`. Sivu ei kysy Finnalta mitään.

Kentät `records.json`:ssa: `la`, `lo` paikka, `g` paikan laatu: ei arvoa = Finnan oma koordinaatti, `1` = likimääräinen (levitetty keltaiseksi), `2` = paikannettu otsikon katu- tai paikannimestä (oranssi, pysyvä).

Työnkulku kun kuvia lisätään:
1. Lataa uudet kuvat Finnasta (pikkukuva 320 px, WEBP 70) ja lisää ne `records.json`:iin.
2. `python3 tools/dedupe.py data/records.json data/t`  poistaa samat kuvat (dHash).
3. `python3 tools/fix_generic.py data/records.json`  levittää Finnan kaupunkikeskipisteet ja sijoittaa tunnetut paikat (Korkeasaari, Suomenlinna ym.).
4. `python3 tools/paikanna.py data/records.json tools/geocache.json 500 540`  hakee katu- ja paikannimet OSM Nominatimista (1 haku/s). Hakutulokset jäävät `geocache.json`:iin.
5. `node --check data/finna_local.js`, vaihda versiotunnus `index.html`:ään ja `finna_local.js`:ään (`?v=`), committaa.

Paikannuskoneen rajat: ehdokkaat otsikosta ja asiasanoista, tulos hyväksytään vain jos OSM:n nimi alkaa samoin ja paikka on alle 8 km Finnan pisteestä.
