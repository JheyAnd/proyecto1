import google.generativeai as genai
import os

# Configura tu clave aquí si no está en el entorno
api_key = os.environ.get("GEMINI_API_KEY", "")
genai.configure(api_key=api_key)

print("--- DIAGNÓSTICO DE MODELOS DISPONIBLES ---")
try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"Modelo encontrado: {m.name}")
except Exception as e:
    print(f"ERROR AL LISTAR MODELOS: {e}")
