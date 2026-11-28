# Adventure 1: Opportunity Cost – visual concept (pracovní návrh v0.3)

Minimalistický vizuální koncept prvního dobrodružství. **Není to hratelný prototyp.**
Obrázky jsou nakreslené kódem (skill `drawing`), ne AI modelem. Vykreslení:

```bash
python3 concept/build_concept.py
```

Výstup v `concept/img/`: `board.png` (přehled), `01_choose.png`, `02_shift.png`, `03_cost.png`, `characters.png`.
Plátno 108×192 (9:16), zvětšené 8× na 864×1536.

## Styl (inspirace krillion.io)
- **Barvy:** MacBook Air „Sky Blue“ (stříbrná modrá), tmavě modrá a jediný růžový akcent. Barvy hrdiny zůstávají podle briefu.
- **Grafika na minimum:** jen ploché plochy, žádné textury ani dithering. Budovy jsou tmavé bloky s růžovými dveřmi.
- **UI jako Krillion:** tmavé boxy se seříznutými rohy (MONEY, TIME), tmavý spodní pruh s textem, tlačítko s růžovým rámečkem, jemné scanlines.
- **Písmo:** VT323 (stejné jako Krillion, licence SIL OFL v `fonts/`), velké rozestupy mezi písmeny. Text se kreslí vektorově přes zvětšený obrázek.

## Příběh ve třech obrazovkách
1. **Choose:** „NEW IN LONDON. ONE EVENING. PICK ONE.“ Tři cíle: CAFE (+£30), MEETUP (6 PM), CONCERT (FREE). Cíle jsou ve světě, ne v tlačítkách.
2. **Live it:** „YOU WORK. THE MEETUP WAITS.“ Hrdina opravdu obsluhuje, v okně vidí meetup, který si nevybral.
3. **The cost:** „YOU GOT +£30. YOU GAVE UP MEETUP.“ A jedna věta: *Opportunity cost is what you give up when you choose.*

## Pracovní předpoklady (potvrď nebo změň)
- Dnešní Londýn, hlavní postava bez jména, pohled shora, minimální UI.
- Hráč má 3 jednotky času („TIME“). Každá z možností zabere všechny, takže lze vybrat jen jednu.

## Poctivě k omezením
- Je to statický koncept; chůze, animace a skutečné ovládání ještě neexistují.
- Scéna 3 ukazuje jako cenu jednu alternativu (meetup). Definice mluví o *nejlepší* alternativě. Hráč zatím nemá jak poznat, která je nejlepší.
- Text definice je pracovní a nemá odborný zdroj (OpenStax, CORE). Nic zatím neověřuje, že hra bude bavit nebo že lidé zaplatí.
- Texty jsou malé; na telefonu je potřeba je ověřit.
