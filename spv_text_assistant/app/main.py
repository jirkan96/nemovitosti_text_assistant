from fastapi import FastAPI, UploadFile, File, Form
from pydantic import BaseModel
from jinja2 import Environment, FileSystemLoader, select_autoescape
from typing import Optional, Dict, Any, List
import os, json
from fastapi.responses import FileResponse
from docxtpl import DocxTemplate
import tempfile
from .rules import required_fields_by_section

TEMPLATES_DIR = os.path.join(os.path.dirname(__file__), "templates")

env = Environment(
    loader=FileSystemLoader(TEMPLATES_DIR),
    autoescape=select_autoescape()
)

class RenderRequest(BaseModel):
    section: str
    inputs: Dict[str, Any]
class ExportRequest(BaseModel):
    kapitoly: dict
    metadata: dict | None = None

class RenderResponse(BaseModel):
    text: str
    missing: List[str] = []

app = FastAPI(title="SPV Text Assistant – API", version="0.1.0")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/render", response_model=RenderResponse)
def render_section(req: RenderRequest):
    # 1) Validace povinných polí
    missing = []
    if req.section in required_fields_by_section:
        for key in required_fields_by_section[req.section]:
            if key not in req.inputs or (isinstance(req.inputs[key], str) and not req.inputs[key].strip()):
                missing.append(key)

    # 2) Načti šablonu
    template_name = f"{req.section}.md.j2"
    template_path = os.path.join(TEMPLATES_DIR, template_name)
    if not os.path.exists(template_path):
        return RenderResponse(text=f"[Šablona {template_name} zatím neexistuje]", missing=missing)

    template = env.get_template(template_name)

    # 3) Vykresli Markdown
    markdown = template.render(**req.inputs, DOPLNIT="[DOPLNIT]")

    return RenderResponse(text=markdown, missing=missing)
@app.post("/export_docx")
def export_docx(req: ExportRequest):
    sablona_path = os.path.join(TEMPLATES_DIR, "sablona.docx")
    if not os.path.exists(sablona_path):
        return {"error": "sablona.docx nenalezena v app/templates"}

    ctx = {}
    # kapitoly (uložené texty)
    for k, v in (req.kapitoly or {}).items():
        ctx[f"text_{k}"] = v

    # metadata (společnost, datum)
    if req.metadata:
        mapping = {
            "společnost": "spolecnost",
            "datum_ocenění": "datum_oceneni",
            "datum_oceneni": "datum_oceneni",
        }
        for k, v in req.metadata.items():
            ctx[mapping.get(k, k)] = v

    doc = DocxTemplate(sablona_path)
    doc.render(ctx)

    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".docx")
    doc.save(tmp.name)

    return FileResponse(
        tmp.name,
        filename="vystup.docx",
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )
