/*
  OTÁZKY PRO HRU „ŽĎÁRILLION“
  ---------------------------
  Každý den hra vybere 7 otázek z tohoto seznamu (když jich je víc než 7, střídají se podle data).
  Typy otázek:

  1) Výběr z možností
     { type: "choice", q: "Text otázky", options: ["A", "B", "C", "D"], answer: 0, explain: "Krátké vysvětlení" }
     answer = pořadí správné možnosti (počítá se od 0).

  2) Napiš odpověď
     { type: "text", q: "Text otázky", answers: ["odpověď", "jiná podoba odpovědi"], explain: "..." }
     answers = všechny přijatelné odpovědi. Velikost písmen a háčky/čárky se nekontrolují.

  3) Odhad čísla
     { type: "number", q: "Text otázky", answer: 1950, tolerance: 5, unit: "", explain: "..." }
     Do ±tolerance = plný počet bodů, dál od výsledku body ubývají.

  Body za otázku: 50–100 za správnou odpověď (čím rychleji, tím víc), 0 za špatnou.
  Podle bodů se vylíhne dinosaurus: 0 vejce · do 49 kompsognátus · 50+ velociraptor
  · 65+ stegosaurus · 80+ triceratops · 90+ brachiosaurus · 98+ tyrannosaurus rex.

  Níže jsou ZÁSTUPNÉ otázky (lorem ipsum), nahraďte je otázkami o naší škole.
*/
window.QUESTIONS = [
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
    q: "At vero eos et accusamus et iusto odio dignissimos?",
    options: ["Ducimus qui", "Blanditiis", "Praesentium", "Voluptatum"],
    answer: 1,
    explain: "Similique sunt in culpa qui officia deserunt mollitia animi."
  },
  {
    type: "choice",
    q: "Itaque earum rerum hic tenetur a sapiente delectus?",
    options: ["Ut aut", "Reiciendis", "Voluptatibus", "Maiores alias"],
    answer: 3,
    explain: "Consequatur aut perferendis doloribus asperiores repellat."
  }
];
