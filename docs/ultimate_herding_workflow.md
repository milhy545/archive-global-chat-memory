# The Ultimate Herding Workflow (Ultimátní Pastevecké Workflow)

Tento dokument slouží jako blueprint pro budoucí iterace Antigravity (Bači) při řešení komplexních softwarových úkolů s využitím Pibotího stáda. Cílem je plná autonomie s minimálním vyrušováním uživatele ("Zero-noise pro Milhyho"). Uživatel do procesu vstupuje **striktně pouze třikrát**:
1. **Zadání:** Iniciální definice úkolu či problematiky.
2. **Schválení:** Zodpovězení doplňujících dotazů od Bači a finální schválení detailního plánu.
3. **Převzetí:** Předání 100% otestovaného a zrevidovaného produktu. Mezistavy jsou plně autonomní.

## Fáze 1: Neviditelná příprava plánu
1. **User Input:** Uživatel zadá cíl (např. "Vytvoř modul X").
2. **Brainstorming:** Agy (Bača) a MiMo (Long-context architekt) v tichosti na pozadí vypracují hrubý návrh.
3. **Audit Plánu:** Mistral Large (Vůdce stáda) návrh nemilosrdně zreviduje.
4. **Smyčka:** Kroky 2 a 3 se opakují, dokud Mistral plán 100% neschválí.
5. **Prezentace:** Teprve perfektně odladěný a bezpečný plán je předložen uživateli. K němu jsou přiloženy *pouze* doplňující otázky, pokud návrh vyžaduje uživatelovo rozhodnutí (např. výběr frameworku nebo HW limitů). Pokud uživatel doplní parametry, proběhne krátké revizní kolečko.

## Fáze 2: Kódování a Základní Testy
1. **Vývoj:** Codestral (Border kolie) napíše zdrojový kód podle schváleného plánu.
2. **Kódová revize a Unit Testy:** Mistral Large kód zreviduje a spustí základní `pytest` / lintery. (Zde lze využít DeepSeek Flash nebo Nemotron pro rychlé iterace chyb z unit testů).
3. **Smyčka:** Codestral a DeepSeek opravují kód, dokud není vše zelené a Mistral nedá zelenou.

## Fáze 3: Návrh E2E Prostředí
1. **E2E Brainstorming:** Agy a MiMo navrhnou E2E Sandbox (izolované Docker kontejnery, Mock API, Chaos generátory) pro plný zátěžový test.
2. **E2E Audit:** Mistral zreviduje bezpečnost a robustnost E2E plánu.

## Fáze 4: Implementace a Běh E2E
1. **Stavba prostředí:** Codestral nakóduje E2E testy, Docker-compose a mockovací skripty.
2. **Jednorázová revize:** Mistral provede rychlou kontrolu testovacího prostředí.
3. **E2E Sprint:** Vypuštění DeepSeek Flash (Splašené jehně) do arény. Spouští E2E testy. Když narazí na chybu, bleskově ji diagnostikuje, opraví kód a točí smyčku, dokud testy nesvítí zeleně.

## Fáze 5: Finální Inspekce (Anti-Cheat)
1. **Dvojitý Audit (Mistral + MiMo):** Po úspěšném E2E sprintu musí Vůdce stáda a MiMo provést závěrečnou hlubokou revizi.
2. **Detekce podvádění:** Cílem je ověřit, zda DeepSeek "neochcal" testy tím, že by například smazal chybující test (Assert True=True), místo aby opravil skutečný bug v kódu.
3. **Doručení čisté vlny:** Jakmile obě autority potvrdí integritu, Agy doručí hotovou a otestovanou práci uživateli.
