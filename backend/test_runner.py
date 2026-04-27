import json
from analyzer import APADeterministicAnalyzer
from database import SessionLocal, engine
from models import Base, Document, TextNode
import uuid

# Asegurar que las tablas existan (para propósitos de prueba rápida)
Base.metadata.create_all(bind=engine)

TEXTO_PRUEBA = """
PLAN DE ESTUDIOS DE INGENIERÍA DE SOFTWARE

Este documento detalla el currículo académico para el año 2026. Según García (2024), la educación superior debe adaptarse a las nuevas arquitecturas de microservicios y sistemas deterministas.

Fundamentos de Programación
Este curso cubre las bases de la lógica algorítmica. Es fundamental entender que la programación es un arte (Knuth, 1968).

"La arquitectura de software se trata de las decisiones importantes que se toman sobre la estructura de un sistema, y el costo de cambiar esas decisiones. Si el desarrollador no tiene cuidado, el sistema puede colapsar bajo su propio peso de complejidad técnica y deuda acumulada durante años de desarrollo desordenado."

Referencias
García, A. (2024). Educación Tecnológica.
Knuth, D. (1968). The Art of Computer Programming.
"""

def run_test():
    analyzer = APADeterministicAnalyzer()
    db = SessionLocal()
    
    print("--- Iniciando Análisis del Documento ---")
    nodes = analyzer.process_document(TEXTO_PRUEBA)
    
    # Ingesta en Base de Datos
    new_doc = Document(id=uuid.uuid4(), title="Plan de Estudios Académico")
    db.add(new_doc)
    db.flush()
    
    for n in nodes:
        node_db = TextNode(
            id=uuid.UUID(n["id"]),
            document_id=new_doc.id,
            node_type=n["type"],
            content=n["content"],
            heading_level=n["metadata"]["heading_level"],
            has_citation=n["metadata"]["has_citation"],
            citation_type=n["metadata"]["citation_type"],
            authors=n["metadata"]["authors"],
            year=n["metadata"]["year"]
        )
        db.add(node_db)
        
    db.commit()
    print(f"Documento '{new_doc.title}' procesado e ingerido con {len(nodes)} nodos.")
    
    # Verificar resultados
    print("\n--- Resultados del Motor ---")
    for n in nodes:
        print(f"[{n['type'].upper()}] (Citación: {n['metadata']['has_citation']}) -> {n['content'][:50]}...")

if __name__ == "__main__":
    run_test()
