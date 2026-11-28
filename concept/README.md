# Adventure 1: Opportunity Cost – visual concept (pracovní návrh v0.2)

Vizuální koncept prvního dobrodružství pro ověření stylu a nálady. **Není to hratelný prototyp.**
Obrázky jsou nakreslené kódem (`build_concept.py`, skill `drawing`), ne generované AI modelem.

**Vizuální styl (v0.2, inspirace krillion.io):** modro-fialovo-růžová paleta (tmavé stíny do námořnické modři, světla do růžové a levandulové, azurová obrysová linka u HUD), plus písmo **VT323**, které Krillion používá. Zlaté jsou jen mince a sluníčka jako malý teplý akcent. Barvy hrdiny zůstávají podle briefu (hnědé vlasy, bílá košile, červená kravata). Paleta vzniká automatickým přemapováním původních teplých barev v kódu (`_remap`), proto lze celý styl změnit na jednom místě.
Texty se kreslí vektorově přes zvětšený obrázek (stejně jako to dělá Krillion), ne po pixelech, protože VT323 je vektorový font a při 16 px se mu rozpadají písmena (M vypadalo jako N). Font je pod licencí SIL OFL (`fonts/`).

Znovu je vykreslíš příkazem:

```bash
python3 concept/build_concept.py
```

Výstup je v `concept/img/`: `board.png` (přehled), `01_arrival.png`, `02_choice.png`, `03_playing.png`, `04_consequence.png`, `characters.png`.
Každá scéna má logické rozlišení 144×256 (9:16) a je zvětšená 6× (864×1536).

## Co koncept ukazuje

| # | Scéna | Co hráč zažije | Ekonomická myšlenka |
|---|-------|----------------|---------------------|
| 1 | Arrival | Hrdina vychází z nádraží s £20 a jedním dnem | Omezené zdroje (peníze, čas) |
| 2 | The choice | Tři příležitosti ve stejný večer: výpomoc v kavárně (£30), networkingový meetup, koncert zdarma | Nelze mít všechno, musí vybrat |
| 3 | Living the choice | Hrdina opravdu obsluhuje v kavárně; skrz okno vidí, jak lidé chodí na meetup | Rozhodnutí se odehraje, ne odklikne |
| 4 | The cost | Je večer, hrdina má +£30, přes ulici vidí rozsvícený meetup a „ducha“ sebe sama, který tam vešel. Do zápisníku se odemkne definice | Oportunitní náklad = hodnota nejlepší alternativy, které ses vzdal |

Další myšlenky v konceptu:
- **Žádné otázky ani tlačítka s odpověďmi.** Možnosti jsou součástí světa (cedule, plakát, fronta lidí).
- **Čas jako 3 sluníčka** vpravo nahoře (ve scéně 2 plná, ve 3. ubývají, ve 4. prázdná). Peníze jsou vlevo nahoře. Jiné UI tam není.
- **Zápisník** v závěru drží krátkou odbornou definici (volitelný prvek z briefu).

## Pracovní předpoklady (potvrď nebo změň)

Tyto body jsem si zvolil sám, protože na ně zatím nepřišla odpověď. Jsou to **návrhy, ne rozhodnutí**:
- Dnešní Londýn, ne retro doba. Nádraží, cihlové fasády, červený autobus, taxík.
- Hlavní postava bez jména. Vzhled podle briefu (hnědé vlasy, bílá košile, červená kravata, tmavé kalhoty, hnědý batoh).
- Pohled shora (top-down, 3/4), chůze po ulici; jedna scéna = jedno obrazovkové dobrodružství.
- Žádné skutečné londýnské památky; jen obecné prvky (nádraží, autobus, telefonní budka).
- Peníze a čas jako minimální HUD.

## Poctivě k omezením

- Grafika vznikla programově. Je konzistentní a levná, ale působí jednodušeji než ručně kreslený pixel art. Pro finální hru je to otevřená otázka.
- Postava je jen 8×14 px a má 3 pózy (zepředu, z boku, zezadu). Chybí animace chůze.
- Ekonomické zjednodušení: ve scéně 4 se „cena“ ukazuje jedna alternativa (meetup). Hráč zatím nemá způsob, jak poznat, která je nejlepší; definice ale mluví o *nejlepší* alternativě. To je potřeba pro skutečné dobrodružství doladit.
- Bez akademické kontroly: text definice je pracovní a vychází z běžné učebnicové formulace. Ke zdroji (OpenStax, CORE) se ještě musí přiřadit odkaz.
- Nic z toho zatím neověřuje, že hra bude bavit nebo že lidé zaplatí.
