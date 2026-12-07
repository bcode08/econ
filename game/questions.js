/*
  OTÁZKY PRO HRU „VÝSTUP“
  ------------------------
  Každý den hra vybere 7 otázek z tohoto seznamu (když jich je víc než 7, střídají se podle data).
  Typy otázek:

  1) Výběr z možností
     { type: "choice", q: "Text otázky", options: ["A", "B", "C", "D"], answer: 0, explain: "Krátké vysvětlení" }
     answer = pořadí správné možnosti (počítá se od 0).

  2) Napiš odpověď
     { type: "text", q: "Text otázky", answers: ["inflace", "inflation"], explain: "..." }
     answers = všechny přijatelné odpovědi. Velikost písmen a háčky/čárky se nekontrolují.

  3) Odhad čísla
     { type: "number", q: "Text otázky", answer: 1776, tolerance: 5, unit: "", explain: "..." }
     Přesně nebo do ±tolerance = plný počet bodů, dál od výsledku body ubývají (nula při 4× tolerance).

  Níže jsou UKÁZKOVÉ otázky, nahraďte je vlastními.
*/
window.QUESTIONS = [
  {
    type: "choice",
    q: "Co je oportunitní náklad?",
    options: [
      "Hodnota nejlepší vzdané alternativy",
      "Součet všech vzdaných alternativ",
      "Cena, kterou za věc zaplatíš",
      "Peníze, které už nevrátíš"
    ],
    answer: 0,
    explain: "Počítá se jen ta nejlepší možnost, kterou jsi kvůli své volbě vzdal."
  },
  {
    type: "text",
    q: "Jak se jmenuje dlouhodobý růst cenové hladiny?",
    answers: ["inflace", "inflation"],
    explain: "Inflace snižuje kupní sílu peněz: za stejnou korunu koupíš méně."
  },
  {
    type: "choice",
    q: "Cena zboží vzroste, nic jiného se nezmění. Poptávané množství…",
    options: ["klesne", "vzroste", "zůstane stejné", "nejdřív vzroste, pak klesne"],
    answer: 0,
    explain: "Zákon klesající poptávky: vyšší cena, menší poptávané množství."
  },
  {
    type: "number",
    q: "Ve kterém roce vyšlo Bohatství národů Adama Smithe?",
    answer: 1776,
    tolerance: 5,
    unit: "",
    explain: "Rok 1776, stejný rok jako americká Deklarace nezávislosti."
  },
  {
    type: "text",
    q: "Jakou měnou se platí ve Spojeném království?",
    answers: ["libra", "libra sterlinku", "libra šterlinků", "britska libra", "pound", "pound sterling", "gbp"],
    explain: "Britská libra (GBP), nejstarší dosud používaná měna na světě."
  },
  {
    type: "choice",
    q: "Co měří HDP?",
    options: [
      "Hodnotu finálních statků a služeb vyrobených v zemi za rok",
      "Všechny peníze v oběhu",
      "Bohatství nejbohatších obyvatel",
      "Rozdíl mezi vývozem a dovozem"
    ],
    answer: 0,
    explain: "Hrubý domácí produkt sčítá jen finální produkci, aby se nic nepočítalo dvakrát."
  },
  {
    type: "choice",
    q: "Kdo v Česku určuje základní úrokovou sazbu?",
    options: ["Česká národní banka", "Ministerstvo financí", "Vláda", "Komerční banky"],
    answer: 0,
    explain: "Měnovou politiku dělá nezávislá ČNB; jejím hlavním cílem je inflace kolem 2 %."
  }
];
