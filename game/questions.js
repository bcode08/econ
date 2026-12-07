/*
  OTÁZKY PRO HRU „ŽĎÁRILLION“
  ---------------------------
  Každý den hra vybere 7 otázek z tohoto seznamu (když jich je víc než 7, střídají se podle data).

  HLAVNÍ TYP: „Jmenuj…“ (jako Krillion: čím vzácnější odpověď, tím víc bodů)
     {
       type: "name",
       q: "Jmenuj …",
       tiers: {
         10:  ["Hlavní název|přezdívka|jiný zápis", "Další odpověď"],
         100: ["Nejvzácnější odpověď"]
       }
     }
     - Klíč (10, 15, 30, 60, 85, 100) = počet bodů za odpovědi v daném řádku.
     - Každá odpověď je jeden text; přezdívky a jiné zápisy odděl svislítkem |.
       První název se hráči ukáže jako „oficiální“.
     - Nezáleží na velkých písmenech, háčcích, čárkách, mezerách ani tečkách
       („P1.1“ = „p 1 1“ = „p11“). U delších slov projde i jeden překlep.
     - Co v databázi není = 0 bodů (vejce).

  Dinosaurus podle bodů: 0 vejce · 10 kompsognátus · 15 velociraptor · 30 stegosaurus
                         · 60 triceratops · 85 brachiosaurus · 100 tyrannosaurus rex

  DALŠÍ TYPY (body 50–100 podle rychlosti odpovědi):
     { type: "choice", q: "…", options: ["A","B","C","D"], answer: 0, explain: "…" }
     { type: "text",   q: "…", answers: ["odpověď", "jiná podoba"], explain: "…" }
     { type: "number", q: "…", answer: 1950, tolerance: 5, unit: "", explain: "…" }
*/
const MISTNOSTI = {
    type: "name",
    q: "Jmenuj místnost ve škole",
    tiers: {
      10: [
        "Chodba|chodby",
        "Jídelna|školní jídelna|jidelna",
        "Sborovna",
        "Křesílka|kresilka|křeslíčka",
        "Šatny|šatna",
        "Schodiště|schody"
      ],
      15: [
        "P1.1", "P1.2", "P1.3", "P1.4",
        "P2.1", "P2.2", "P2.3",
        "USV",
        "P3.1", "P3.2", "P3.3",
        "Učebna VV|VV|výtvarka|výtvarná výchova|učebna výtvarky|učebna výtvarné výchovy",
        "Učebna HV|HV|hudebna|hudebka|hudební výchova|učebna hudebky|učebna hudební výchovy",
        "Hala",
        "Tělocvična Parlerova|Parlerova|tělocvična|tělocvik|tělocvična na Parlerově",
        "Venkovní hřiště|hřiště",
        "Toalety|toaleta|záchody|záchod|WC|hajzl"
      ],
      30: [
        "Tělocvična Hladkov|Hladkov|tělocvična na Hladkově",
        "Kabinet ČJ|kabinet češtiny|kabinet českého jazyka",
        "Kabinet matematiky|kabinet mat|kabinet matiky|kabinet matky",
        "Kabinet fyziky|kabinet fyz|kabinet fyzy",
        "Kabinet chemie|kabinet chem",
        "Kabinet cizích jazyků|kabinet jazyků",
        "Kabinet biologie|kabinet bio",
        "Aula",
        "H1.1", "H1.2", "H1.3", "H2.1", "H2.2", "H3.1",
        "Ředitelna|ředitelství|kancelář ředitele|ředitel"
      ],
      60: [
        "Sklepení|sklep",
        "Střecha",
        "Kabinet společenských věd|kabinet ZSV",
        "Kabinet TV|kabinet tělocviku|kabinet tělesné výchovy",
        "Knihovna",
        "Učebna informatiky|počítačová učebna|počítačovka|učebna IVT|informatika",
        "Laboratoř fyziky|laborka fyziky|fyzikální laboratoř",
        "Laboratoř biologie|laborka biologie|biologická laboratoř|laborka bia",
        "Laboratoř chemie|laborka chemie|chemická laboratoř"
      ],
      85: [
        "Chemický sklad|sklad chemikálií|sklad chemie",
        "Terasa",
        "Zahrádka|atrium|dvůr|zahrada",
        "Venkovní jídelna",
        "Zástupci ředitele|zástupce ředitele|kancelář zástupců|zástupkyně",
        "Hospodářka|kancelář hospodářky",
        "Kuchyňka",
        "Lezecká stěna|horolezecká stěna|lezečka"
      ],
      100: [
        "Posilovna|posilka",
        "Včelí terasa"
      ]
    }
  };

// Hodnocení z hodnoticí stránky. Mimo hru: Jan Růžička, Daniela Hozdová, Eva Kaslová, Monika Příplatová, Martin Wohanka.
const UCITELE = {
    type: "name",
    q: "Vzpomeň si na učitele",
    tiers: {
      10: [
        "Blanka Pešoutová|Pešoutová|Pešoutová Blanka",
        "Blanka Činátlová|Činátlová|Činátlová Blanka",
        "Jana Fantová|Fantová|Fantová Jana",
        "Marek Hovorka|Hovorka|Hovorka Marek",
        "Helena Koubková|Koubková|Koubková Helena",
        "Adéla Brožová|Brožová|Brožová Adéla",
        "Lucie Jeníčková|Jeníčková|Jeníčková Lucie",
        "Filip Beran|Beran|Beran Filip",
        "Ludmila Knappová|Knappová|Knappová Ludmila",
        "Jan Matoušek|Matoušek|Matoušek Jan",
        "Peter Višňovský|Višňovský|Višňovský Peter",
        "Sylva Jarošová|Jarošová|Jarošová Sylva",
        "Martin Kapoun|Kapoun|Kapoun Martin",
        "Radek Šmíd|Šmíd|Šmíd Radek",
        "Jana Hlávková|Hlávková|Hlávková Jana",
        "František Kučera|Kučera|Kučera František",
        "Jan Kolář|Kolář|Kolář Jan",
        "Štěpán Molt|Molt|Molt Štěpán",
        "Eva Neumannová|Neumannová|Neumannová Eva",
        "Miroslav Pešek|Pešek|Pešek Miroslav",
        "Petr Soulek|Soulek|Soulek Petr",
        "Jan Pulec|Pulec|Pulec Jan",
        "Jakub Velenský|Velenský|Velenský Jakub",
        "Milena Bustová|Bustová|Bustová Milena",
        "Marcela Grabmüllerová|Grabmüllerová|Grabmüllerová Marcela|Grabmullerová|Grabmüllerka"
      ],
      15: [
        "Michaela Bečková|Bečková|Bečková Michaela",
        "Robert Müller|Müller|Müller Robert|Muller|Miller",
        "Kateřina Pastrňáková|Pastrňáková|Pastrňáková Kateřina",
        "Alena Skarnitzlová|Skarnitzlová|Skarnitzlová Alena",
        "Alena Kingham|Kingham|Kingham Alena",
        "Aneta Fuksová|Fuksová|Fuksová Aneta",
        "Hana Korbeliusová|Korbeliusová|Korbeliusová Hana",
        "Jan Turnovský|Turnovský|Turnovský Jan",
        "Helena Kalousová|Kalousová|Kalousová Helena",
        "Roman Michálek|Michálek|Michálek Roman",
        "Vladimír Šmahaj|Šmahaj|Šmahaj Vladimír",
        "Karel Žďárek|Žďárek|Žďárek Karel|ředitel|pan ředitel"
      ],
      30: [
        "Markéta Becková|Becková|Becková Markéta",
        "Olga Hrubá|Hrubá|Hrubá Olga",
        "Mariana Prouzová|Prouzová|Prouzová Mariana",
        "Iva Hájková|Hájková|Hájková Iva",
        "Milan Ondič|Ondič|Ondič Milan",
        "Kateřina Herynková|Herynková|Herynková Kateřina",
        "Anna Čumlivská|Čumlivská|Čumlivská Anna",
        "Jakub Šebek|Šebek|Šebek Jakub",
        "Marie Gregorová|Gregorová|Gregorová Marie",
        "Veronika Sirovátková|Sirovátková|Sirovátková Veronika",
        "Pavel Vávra|Vávra|Vávra Pavel",
        "Martina Broncová|Broncová|Broncová Martina",
        "Petr Zemánek|Zemánek|Zemánek Petr",
        "Martin Bouma|Bouma|Bouma Martin",
        "Magdalena Capková|Capková|Capková Magdalena",
        "Adam Kozák|Kozák|Kozák Adam",
        "Igor Vujovič|Vujovič|Vujovič Igor",
        "Barbora Semerádová|Semerádová|Semerádová Barbora|psycholožka|školní psycholožka"
      ],
      60: [
        "Tomáš Harcuba|Harcuba|Harcuba Tomáš",
        "Radim Friedel|Friedel|Friedel Radim",
        "Dana Rakovcová|Rakovcová|Rakovcová Dana",
        "Lydia Ceháková|Ceháková|Ceháková Lydia",
        "Michal Janík|Janík|Janík Michal",
        "Anna Otrubová|Otrubová|Otrubová Anna",
        "Štěpán Tichý|Tichý|Tichý Štěpán",
        "Hana Schorná|Schorná|Schorná Hana",
        "Jan Bárta|Bárta|Bárta Jan",
        "Ondřej Černý|Černý|Černý Ondřej"
      ],
      85: [
        "Emily Průcha|Průcha|Průcha Emily",
        "Michaela Beránková|Beránková|Beránková Michaela",
        "Štěpán Chytrý|Chytrý|Chytrý Štěpán",
        "Václav Akrman|Akrman|Akrman Václav"
      ],
      100: [
        "Nghia Phung|Phung|Phung Nghia|Nghia",
        "Kristýna Krejčiříková|Krejčiříková|Krejčiříková Kristýna",
        "Dana Němečková|Němečková|Němečková Dana",
        "Karla Chmelíková|Chmelíková|Chmelíková Karla"
      ]
    }
  };

// Pořadí otázek ve hře: střídají se místnosti a učitelé.
window.QUESTIONS = [MISTNOSTI, UCITELE, MISTNOSTI, UCITELE, MISTNOSTI, UCITELE, MISTNOSTI];
