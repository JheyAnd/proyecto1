from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
import json
from fastapi.responses import FileResponse
import tempfile
import uuid
import re

app = FastAPI(title="APA 7 Formatter (Rule-Based)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AtributosAPA(BaseModel):
    heading_level: Optional[int] = None
    citation_authors: Optional[List[str]] = None
    citation_year: Optional[str] = None

class NodoTexto(BaseModel):
    node_id: str
    parent_id: Optional[str] = None
    node_type: str 
    raw_text: str
    attributes: AtributosAPA

class ProcesarTextoRequest(BaseModel):
    texto: str

class ExportarWordRequest(BaseModel):
    nodos: List[NodoTexto]

def parse_text_heuristics(texto: str) -> List[NodoTexto]:
    """
    Analiza el texto usando reglas lógicas en lugar de IA.
    """
    # Dividir por párrafos (doble salto de línea)
    raw_paragraphs = [p.strip() for p in re.split(r'\n\s*\n', texto) if p.strip()]
    nodos = []
    
    for i, p in enumerate(raw_paragraphs):
        node_id = str(uuid.uuid4())
        node_type = "paragraph"
        attrs = AtributosAPA()
        
        # REGLA 1: ¿Es un título? 
        # (Línea corta, menos de 80 caracteres, y no termina en punto o es "DIA X")
        is_short = len(p) < 80
        no_period = not p.endswith('.')
        is_day_header = re.match(r'^(Día|DIA|Dia|Capitulo|Sección)\s+\d+', p, re.I)
        
        if (is_short and no_period) or is_day_header:
            node_type = "heading"
            attrs.heading_level = 1 if i == 0 else 2
            # Si parece ser un título principal
            if p.isupper() or is_day_header:
                attrs.heading_level = 1
        
        # REGLA 2: ¿Es una cita en bloque?
        # (Más de 40 palabras aprox. 250 caracteres)
        elif len(p.split()) > 40:
            # Aquí podríamos intentar detectar si tiene comillas o paréntesis de cita
            if '"' in p or '(' in p:
                node_type = "blockquote"
        
        # REGLA 3: ¿Es una referencia?
        # (Si está al final y tiene formato de autor/año)
        if i > len(raw_paragraphs) - 5: # Solo mirar los últimos párrafos
            if re.search(r'\(\d{4}\)', p):
                node_type = "reference"

        nodos.append(NodoTexto(
            node_id=node_id,
            parent_id=None,
            node_type=node_type,
            raw_text=p,
            attributes=attrs
        ))
    
    return nodos

@app.post("/api/analizar", response_model=List[NodoTexto])
async def analizar_texto(request: ProcesarTextoRequest):
    try:
        # Usamos la lógica de reglas en lugar de llamar a OpenAI/Gemini
        return parse_text_heuristics(request.texto)
    except Exception as e:
        print(f"ERROR: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/exportar")
async def exportar_word(request: ExportarWordRequest):
    document = Document()
    
    # --- CONFIGURACIÓN GLOBAL DE ESTILO (APA 7) ---
    style = document.styles['Normal']
    font = style.font
    font.name = 'Times New Roman'
    font.size = Pt(12)
    
    # Interlineado doble (2.0)
    style.paragraph_format.line_spacing = 2.0
    # Alineación Justificada (según solicitud del usuario)
    style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    
    # --- CONFIGURACIÓN DE MÁRGENES (2.54 cm) ---
    for section in document.sections:
        section.top_margin = Cm(2.54)
        section.bottom_margin = Cm(2.54)
        section.left_margin = Cm(2.54)
        section.right_margin = Cm(2.54)
    
    for nodo in request.nodos:
        if nodo.node_type == "heading":
            # APA 7: Títulos centrados y en negrita
            p = document.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(nodo.raw_text)
            run.bold = True
            run.font.name = 'Times New Roman'
            run.font.size = Pt(12)
            
        elif nodo.node_type == "paragraph":
            p = document.add_paragraph(nodo.raw_text)
            # Sangría de primera línea a 1.27 cm
            p.paragraph_format.first_line_indent = Cm(1.27)
            
        elif nodo.node_type == "blockquote":
            # Cita en bloque: Sangría izquierda completa de 1.27 cm
            p = document.add_paragraph(nodo.raw_text)
            p.paragraph_format.left_indent = Cm(1.27)
            # Las citas en bloque no suelen llevar sangría de primera línea extra
            p.paragraph_format.first_line_indent = 0
            
        elif nodo.node_type == "reference":
            # Referencias: Sangría francesa (Hanging indent)
            p = document.add_paragraph(nodo.raw_text)
            p.paragraph_format.left_indent = Cm(1.27)
            p.paragraph_format.first_line_indent = Cm(-1.27)
            
        else:
            document.add_paragraph(nodo.raw_text)

    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".docx")
    document.save(temp_file.name)
    temp_file.close()
    
    return FileResponse(
        temp_file.name, 
        media_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        filename="Documento_Final_APA7.docx"
    )
