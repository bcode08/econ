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
window.QUESTIONS = [
  {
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
  },
  {
    type: "choice",
    q: "Lorem ipsum dolor sit amet, consectetur adipiscing elit?",
    options: ["Lorem ipsum", "Dolor sit", "Amet consectetur", "Adipiscing elit"],
    answer: 0,
    explain: "Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua."
  },
  {
    type: "text",
    q: "Ut enim ad minim veniam, quis nostrud exercitation?",
    answers: ["lorem", "lorem ipsum"],
    explain: "Správná odpověď je „lorem“. Duis aute irure dolor in reprehenderit."
  },
  {
    type: "choice",
    q: "Excepteur sint occaecat cupidatat non proident?",
    options: ["Sunt in culpa", "Qui officia", "Deserunt mollit", "Anim id est"],
    answer: 2,
    explain: "Nemo enim ipsam voluptatem quia voluptas sit aspernatur."
  },
  {
    type: "number",
    q: "Quis autem vel eum iure reprehenderit, anno domini?",
    answer: 1950,
    tolerance: 5,
    unit: "",
    explain: "Lorem ipsum: rok 1950. Neque porro quisquam est qui dolorem."
  },
  {
    type: "text",
    q: "Nam libero tempore, cum soluta nobis est eligendi?",
    answers: ["ipsum"],
    explain: "Správná odpověď je „ipsum“. Temporibus autem quibusdam et aut officiis."
  },
  {
    type: "choice",
    q: "Itaque earum rerum hic tenetur a sapiente delectus?",
    options: ["Ut aut", "Reiciendis", "Voluptatibus", "Maiores alias"],
    answer: 1,
    explain: "Similique sunt in culpa qui officia deserunt mollitia animi."
  }
];
