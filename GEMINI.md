# Ohjeet tekoälyavustajille (Gemini, Claude)

Tässä repossa työskentelee kaksi tekoälyä samaan aikaan. Noudata näitä aina:

1. Ennen kuin aloitat: `git fetch` ja `git pull --rebase origin main`.
2. Ennen jokaista pushia: `git fetch` ja `git pull --rebase origin main` uudelleen. Älä koskaan `git push --force`.
3. Älä korvaa koko `index.html`-tiedostoa vanhalla kopiolla. Muokkaa vain sitä kohtaa, jota pyydettiin, ja katso `git diff` ennen committia.
4. Tee pieniä committeja ja pushaa vasta, kun sivu toimii (ei JS-virheitä).
5. Älä muuta tiedostoa `CNAME` äläkä DNS-asetuksia. Domain on suomiennen.fi.
6. Kuvissa vain rakennukset ja maisemat, ei muotokuvia eikä ryhmäkuvia. Kuvien tulee olla oikeilla paikoillaan.
7. Älä poista tai muuta AdSense-koodia (`<script ... adsbygoogle.js>` ja `<meta name="google-adsense-account">` index.html:n `<head>`-osassa) äläkä tiedostoa `ads.txt`.
