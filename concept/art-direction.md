# Art direction + storyboard (podle reference od zadavatele)

Reference: 5 vertikálních panelů, chibi pixel art, Londýn. **Tohle je cílový vzhled.** Dřívější kódem kreslené verze (v0.1 až v0.3) ho nedosahují a jsou zastaralé.

## Co referenci dělá dobrou
- **Postava:** chibi poměry (velká hlava, skoro půlka těla), čistý tmavý obrys, hnědé rozčepýřené vlasy, bílá košile, červená kravata, hnědý batoh. Má výrazy (úsměv, pěst).
- **Prostředí:** poznatelný Londýn (Big Ben, Temže, červený autobus, lampa, strom, cihlové a kamenné fasády), vrstvené plány, hloubka.
- **Paleta:** světlá modro-fialová (periwinkle / sky blue), tmavě modrá, teplé červené akcenty (kravata, markýza, autobus), zeleň stromů.
- **UI:** tmavě modrý horní pruh, vlevo „DAY 01“, vpravo peníze (£0 → £40), tučný monospace. Bílé zaoblené bubliny a štítky. Ukazatel „1 hour left“, ukazatel postupu 2/5. Tlačítko „Continue“.
- **Příběh je správně i odborně:** hráč vybírá z CAFÉ £20, OFFICE £40, SHOP £30. Bere nejlepší (£40), ale **oportunitní náklad je £30**, hodnota *nejlepší vzdané* alternativy, ne součet. Tím se opravuje i moje dřívější výhrada.

## Storyboard (5 panelů)
| # | Scéna | Text | Peníze |
|---|-------|------|--------|
| 1 | Nábřeží Temže, Big Ben, hrdina vlevo, kavárna vpravo | „One hour before my meeting.“ | £0 |
| 2 | Ulice se třemi obchody: CAFÉ £20, OFFICE £40, SHOP £30; štítek „1 hour left“ | | £0 |
| 3 | Kancelář: stůl, okno s Big Benem, hrdina třídí papíry; IN / OUT schránky | „Sort the files“, ukazatel 2/5 | £0 |
| 4 | Hrdina se raduje, vedle „+£40“ | „Shift complete“ | £0 |
| 5 | Ulice znovu: CAFÉ a SHOP mají stažené rolety „CLOSED“, OFFICE otevřená | „Opportunity cost: £30 – The value of your best forgone alternative.“ [Continue] | £40 |

## Jak to vyrobit
1. **Generátor (Midjourney, ChatGPT apod.) vytvoří jen obrázky bez textu.** Úpravy pozadí a rolet řeší ve 2. a 5. panelu variací stejného obrázku. Postavu vždy dává ze stejného referenčního obrázku.
2. **HUD, štítky, bubliny a texty skládám já kódem** přes hotové obrázky (jeden font, bez překlepů, snadná změna ceny nebo jazyka).
3. Pro finální hru: z jednotlivých prvků (postava, obchody, kancelář) udělat samostatné sprity. To už není práce pro koncept.

## Společný stylový blok (vlož na začátek každého promptu)
```
Cute 2D pixel art game scene, vertical 9:16 composition, chibi character proportions,
clean dark navy outlines, soft periwinkle and sky-blue palette with warm red accents,
flat shading with small highlights, cozy nostalgic mood, simple readable shapes,
no text, no letters, no numbers, no UI.
```

## Zámek postavy (vlož do každého promptu s hrdinou)
```
Same character in every image: young man, chibi proportions, messy brown hair,
white shirt, red tie, dark trousers, brown backpack, friendly face with dot eyes.
```

## Prompty pro jednotlivé panely
1. `Riverside in London, Thames in the background, Big Ben and Westminster across the water, red double-decker bus on the bridge, lamp post and big tree on the left, a cafe with striped awning and a red door on the right, character standing on the pavement looking ahead, calm morning sky. Leave the top 12% empty for a header.`
2. `London street with three shopfronts side by side: a cafe with striped awning and a coffee-cup window, a glass-front office with a bar-chart in the window, a small shop with a bag in the window. Empty signboards above each shop. Character stands at the left edge on the pavement, tree and lamp post behind. Leave the top 12% empty.`
3. `Inside a small office, large window with Big Ben in the distance, wooden desk with a stack of papers, three loose sheets, two empty trays (left and right), plant on the left, shelf with binders on the right, character sitting at the desk holding a sheet. Empty strip at the bottom of the image for text.`
4. `Same office as before, character smiling and raising a fist in celebration, small sparkle lines near the fist, empty space on the right for a payment label.`
5. `Same London street with the three shops: the cafe and the small shop have closed metal shutters, the office is open with light in the window. Character stands at the left edge, tired but calm. Empty signboards above the shops. Empty strip at the bottom for text.`

## Otevřené otázky
- Má hrdina jméno? Ve scénách mluví („One hour before my meeting.“), takže by mu jméno nebo styl hlasu pomohly.
- V jakém tempu se hra opakuje (každý den nový obchod/nabídka)? Viz původní brief, otevřený bod.
- Autorská práva: jak byla referenční ukázka vytvořena? Jde-li o výstup AI generátoru, je potřeba ověřit jeho podmínky pro komerční použití v placené hře.
