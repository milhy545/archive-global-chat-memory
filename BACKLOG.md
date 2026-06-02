# 📦 Project Backlog & Ideas Box

Tento soubor slouží jako schránka na nápady (Ideas Box) pro budoucí vývoj a vylepšování nástroje Archive Global Chat Memory. Pokud vás napadne nějaká funkce, ale nechcete ji hned programovat, zapíše se sem.

## 💡 Návrhy pro budoucí vývoj (Future Roadmap)

### 1. State Reconstruction & Recovery Tool (Self-Healing deníčků)
**Popis:** Nástroj nebo dodatečná spouštěcí funkce (např. `scripts/rebuild_state.py`), která dokáže automaticky opravit ztrátu lokálních stavových dat. 
**Případ užití:** Pokud uživatel omylem smaže nebo z důvodu chyby systému dojde k poškození lokálního souboru `archive_state.json` (případně `pending_mcp_sync.json`).
**Navrhované řešení:** 
- Nástroj by se připojil přes MCP a proskenoval celou `advanced-memory` na Mega-Orchestrátoru.
- Našel by všechny archivační záznamy, které už na HASu historicky existují a byly úspěšně zpracovány.
- Z těchto nalezených dat by zpětně (reverzně) vygeneroval nový, plně aktuální seznam do `archive_state.json`.
- Systém by tak získal schopnost dokonalé "samo-léčby" (Self-Healing) bez jakékoliv ztráty kontinuity.
