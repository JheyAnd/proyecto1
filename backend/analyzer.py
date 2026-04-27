import re
import uuid
from typing import List, Dict, Any, Optional

class APADeterministicAnalyzer:
    """
    Motor de análisis léxico basado en reglas estáticas para APA 7.
    """
    
    def __init__(self):
        # Patrón para Citas Parentéticas: (Apellido, Año) o (Apellido y Apellido, Año)
        self.regex_parenthetical = re.compile(r'\(([^,)]+),\s*(\d{4})\)')
        
        # Patrón para Citas Narrativas: Apellido (Año)
        self.regex_narrative = re.compile(r'([A-Z][a-zñáéíóú]+)\s*\((\d{4})\)')

    def clean_text(self, text: str) -> str:
        return text.strip()

    def identify_node(self, block: str, last_heading_level: int = 0) -> Dict[str, Any]:
        content = self.clean_text(block)
        words = content.split()
        word_count = len(words)
        
        node_id = str(uuid.uuid4())
        node_type = "paragraph"
        metadata = {
            "heading_level": None,
            "has_citation": False,
            "citation_type": None,
            "authors": None,
            "year": None
        }

        # 1. Regla de Headings (Heurística Senior de Jerarquía)
        is_title_case = content[0].isupper() if content else False
        
        # Patrón para detectar numeración (ej: 1.1.2)
        numbering_match = re.match(r'^(\d+(\.\d+)*)', content)
        
        if word_count < 15 and not content.endswith('.') and is_title_case:
            node_type = "heading"
            
            # Prioridad 1: Numeración explícita
            if numbering_match:
                # Contamos cuántos puntos hay para determinar el nivel
                dots = numbering_match.group(1).count('.')
                metadata["heading_level"] = min(dots + 1, 5)
            # Prioridad 2: TODO EN MAYÚSCULAS es Nivel 1
            elif content.isupper():
                metadata["heading_level"] = 1
            # Prioridad 3: Secuencial por defecto
            else:
                metadata["heading_level"] = last_heading_level + 1 if last_heading_level < 5 else 2
                
            return self._build_node(node_id, node_type, content, metadata)

        # 2. Regla de Blockquotes (APA 7: > 40 palabras)
        if word_count >= 40:
            node_type = "blockquote"
            # Limpieza de comillas dobles extremas
            content = re.sub(r'^["\']|["\']$', '', content)

        # 3. Detección de Citas (Regex Pipeline)
        parenthetical_match = self.regex_parenthetical.search(content)
        narrative_match = self.regex_narrative.search(content)

        if parenthetical_match:
            metadata["has_citation"] = True
            metadata["citation_type"] = "parenthetical"
            metadata["authors"] = [a.strip() for a in re.split(r' y | & |,', parenthetical_match.group(1))]
            metadata["year"] = parenthetical_match.group(2)
        elif narrative_match:
            metadata["has_citation"] = True
            metadata["citation_type"] = "narrative"
            metadata["authors"] = [narrative_match.group(1)]
            metadata["year"] = narrative_match.group(2)

        # 4. Detección de Referencias (Heurística simple)
        if node_type == "paragraph" and re.search(r'^[A-Z].+,\s[A-Z]\.\s\(\d{4}\)\.', content):
            node_type = "reference"

        return self._build_node(node_id, node_type, content, metadata)

    def _build_node(self, node_id: str, node_type: str, content: str, metadata: Dict) -> Dict:
        return {
            "id": node_id,
            "type": node_type,
            "content": content,
            "metadata": metadata
        }

    def process_document(self, raw_text: str) -> List[Dict[str, Any]]:
        # División por bloques deterministas
        blocks = [b for b in re.split(r'\n\s*\n', raw_text) if b.strip()]
        processed_nodes = []
        current_heading_level = 0
        
        for block in blocks:
            node = self.identify_node(block, current_heading_level)
            if node["type"] == "heading":
                current_heading_level = node["metadata"]["heading_level"]
            processed_nodes.append(node)
            
        return processed_nodes
