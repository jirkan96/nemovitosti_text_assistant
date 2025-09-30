import streamlit as st
from jinja2 import Environment, FileSystemLoader, select_autoescape
import os, json
import requests

st.set_page_config(page_title="SPV Textační asistent (MVP)", layout="centered")

TEMPLATES_DIR = os.path.join(os.path.dirname(__file__), "..", "app", "templates")
env = Environment(loader=FileSystemLoader(TEMPLATES_DIR), autoescape=select_autoescape())

st.title("SPV Textační asistent – MVP")
st.caption("Jednoduché generování textace z šablon (1.1, 1.2, 2.4).")

section = st.selectbox("Vyber kapitolu", ["1_1", "1_2", "2_4"])

def render(section, inputs):
    template_name = f"{section}.md.j2"
    try:
        template = env.get_template(template_name)
    except:
        return f"[Šablona {template_name} zatím neexistuje]"
    return template.render(**inputs, DOPLNIT="[DOPLNIT]")

if section == "1_1":
    st.subheader("1.1 Účel a předmět ocenění")
    společnost = st.text_input("Společnost")
    ič_společnosti = st.text_input("IČ společnosti")
    sídlo_společnosti = st.text_input("Sídlo společnosti")
    rejstřík_popis = st.text_input("Rejstřík – popis (např. Krajský soud…, oddíl…, vložka…)")
    vlastník_fondu = st.text_input("Vlastník – fond")
    ič_fondu = st.text_input("IČ fondu")
    sídlo_fondu = st.text_input("Sídlo fondu")
    právní_opora = st.text_input("Právní opora (např. § 196 ZISIF)")
    datum_ocenění = st.text_input("Datum ocenění (DD.MM.YYYY)")

    if st.button("Vygenerovat text"):
        inputs = {
            "společnost": společnost,
            "ič_společnosti": ič_společnosti,
            "sídlo_společnosti": sídlo_společnosti,
            "rejstřík_popis": rejstřík_popis,
            "vlastník_fondu": vlastník_fondu,
            "ič_fondu": ič_fondu,
            "sídlo_fondu": sídlo_fondu,
            "právní_opora": právní_opora,
            "datum_ocenění": datum_ocenění,
        }
        md = render(section, inputs)
        st.markdown(md)

elif section == "1_2":
    st.subheader("1.2 Podklady a literatura")
    datum_výkazů = st.text_input("Datum výkazů (DD.MM.YYYY)")
    podklady = st.text_area("Podklady (každý na nový řádek)")
    podklady_veřejné = st.text_area("Veřejné zdroje (každý na nový řádek)", "Obchodní rejstřík\nKatastr nemovitostí")
    literatura = st.text_area("Literatura (každý na nový řádek)", "Mařík 2003\nMařík 2018\nOZ\nZOK\nZISIF\nVyhl. 244/2013\nZákon o účetnictví")

    if st.button("Vygenerovat text"):
        inputs = {
            "datum_výkazů": datum_výkazů,
            "podklady": [x for x in podklady.splitlines() if x.strip()],
            "podklady_veřejné": [x for x in podklady_veřejné.splitlines() if x.strip()],
            "literatura": [x for x in literatura.splitlines() if x.strip()],
        }
        md = render(section, inputs)
        st.markdown(md)

elif section == "2_4":
    st.subheader("2.4 Závěrečný výrok")
    společnost = st.text_input("Společnost")
    ič_společnosti = st.text_input("IČ společnosti")
    vlastník_fondu = st.text_input("Vlastník – fond")
    ič_fondu = st.text_input("IČ fondu")
    datum_ocenění = st.text_input("Datum ocenění (DD.MM.YYYY)")
    částka_číslem = st.text_input("Částka číslem (Kč)")
    částka_slovy = st.text_input("Částka slovy")

    if st.button("Vygenerovat text"):
        inputs = {
            "společnost": společnost,
            "ič_společnosti": ič_společnosti,
            "vlastník_fondu": vlastník_fondu,
            "ič_fondu": ič_fondu,
            "datum_ocenění": datum_ocenění,
            "částka_číslem": částka_číslem,
            "částka_slovy": částka_slovy,
        }
        md = render(section, inputs)
        st.markdown(md)

from docxtpl import DocxTemplate
from io import BytesIO
import os

st.header("Export do DOCX")
st.caption(
    "Používá šablonu `app/templates/sablona.docx`. "
    "Do šablony vlož placeholdry: {{ text_1_1 | safe }}, {{ text_1_2 | safe }}, "
    "{{ text_2_4 | safe }}, {{ spolecnost }}, {{ datum_oceneni }}."
)

col1, col2 = st.columns(2)
with col1:
    meta_spolecnost = st.text_input("Společnost (do šablony)")
with col2:
    meta_datum = st.text_input("Datum ocenění (např. 31.12.2024)")

if st.button("Vygenerovat a stáhnout DOCX"):
    # 1) Připrav kontext
    ctx = {}
    # texty kapitol uložené během generování (viz dřívější st.session_state['texts'])
    for k, v in st.session_state.get("texts", {}).items():
        # očekáváme klíče "1_1","1_2","2_4" -> v šabloně jsou jako {{ text_1_1 }} atd.
        ctx[f"text_{k}"] = v

    # metadata
    ctx["spolecnost"] = meta_spolecnost
    # sjednotíme název placeholderu v šabloně na datum_oceneni
    ctx["datum_oceneni"] = meta_datum

    # 2) Najdi šablonu
    template_path = os.path.join(os.path.dirname(__file__), "..", "app", "templates", "sablona.docx")
    if not os.path.exists(template_path):
        st.error("Šablona sablona.docx nebyla nalezena v app/templates/")
    else:
        # 3) Render a stažení
        doc = DocxTemplate(template_path)
        doc.render(ctx)

        buffer = BytesIO()
        doc.save(buffer)
        buffer.seek(0)

        st.download_button(
            "Stáhnout DOCX",
            data=buffer,
            file_name="vystup.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )