# SPV Textační asistent – Starter Kit (CZ)

Tento balíček je *úplné minimum* pro MVP textačního asistenta podle tvé struktury
(typ „nemovitostní SPV – pouze pozemek“). Nejsou zde napojení na LLM ani RAG –
generuje se z **šablon**. LLM lze doplnit později.

---

## Co je JSON (stručně pro začátečníka)
**JSON** je jednoduchý způsob, jak zapsat data jako „slovník“: *klíč : hodnota*.
Příklad s identifikací společnosti pro kapitolu 1.1:
```json
{
  "společnost": "SPILBERK SPV beta s.r.o.",
  "ič_společnosti": "01890409",
  "sídlo_společnosti": "Jaselská 206/27, 602 00 Brno",
  "rejstřík_popis": "Krajský soud v Brně, oddíl C, vložka 98185",
  "vlastník_fondu": "Název fondu s.r.o.",
  "ič_fondu": "12345678",
  "sídlo_fondu": "Ulice 1, Praha",
  "právní_opora": "§ 196 zákona č. 240/2013 Sb.",
  "datum_ocenění": "2024-12-31"
}
```
Klíče jsou vždy v uvozovkách, hodnoty jsou texty (v uvozovkách), čísla nebo seznamy.

---

## 1) Instalace nástrojů
1. Nainstaluj **Python 3.11+** z python.org.
2. Nainstaluj **VS Code** (doporučeno) a **Git** (volitelné).
3. Otevři terminál v této složce a vytvoř virtuální prostředí:
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # macOS/Linux:
   source .venv/bin/activate
   ```
4. Nainstaluj balíčky:
   ```bash
   pip install -r requirements.txt
   ```

---

## 2) Spuštění „Text Serveru“ (FastAPI)
1. V aktivním venv spusť server:
   ```bash
   uvicorn app.main:app --reload
   ```
2. Otevři prohlížeč: http://127.0.0.1:8000/docs – uvidíš API dokumentaci.
3. Vyzkoušej endpoint **/render**: vyber `POST /render` a vlož JSON (viz `app/sample_inputs.json`).

---

## 3) Spuštění jednoduchého UI (Streamlit)
1. V jiném terminálu (se stejným venv) spusť:
   ```bash
   streamlit run streamlit/app.py
   ```
2. Otevře se formulář s kapitolami (1.1, 1.2, 2.4). Vyplň hodnoty a klikni na **Vygenerovat text**.

---

## 4) Jak to funguje uvnitř
- **Šablony** jsou v `app/templates/*.md.j2` (Jinja2). Měníš text bez programování.
- **app/main.py** má endpoint `/render`, který:
  1) načte šablonu dle `section`,
  2) vykreslí ji daty (`inputs`),
  3) vrátí výsledný Markdown.
- **Kontroly**: `app/rules.py` drží přehled povinných polí pro každou kapitolu.

---

## 5) Další kroky (volitelné)
- Přidej kapitoly (1.3, 2.1, 2.2, 2.3) a jejich šablony.
- Napoj **2.3** na Excel/CSV export z Nemexpress + rozvahu (viz TODO v `app/main.py`).
- Přidej **LLM**: volání poskytovatele v `app/llm_stub.py` (nyní je prázdné).

---

## 6) Tipy k rigiditě
- 1.5, 1.6, 3.1 nech vždy **fixně** (vložit beze změn ze šablony firmy).
- 2.1 udělej jako **checkboxy** ve Streamlit (ukázka je nachystaná).
- 2.4 (závěrečný výrok) bere jména a datum z 1.1 + částku z 2.3.

---

## 7) Příklady vstupů
Viz `app/sample_inputs.json` – můžeš upravit a vložit rovnou do `/render`.

---

## 8) Export
Výsledek je Markdown – lze zkopírovat do Wordu, nebo později doplnit export do DOCX/PDF.
