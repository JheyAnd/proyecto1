# 🎓 APA 7 Full-Stack Formatter

Sistema profesional de análisis léxico determinista para la estructuración y formateo automático de documentos bajo la norma **APA 7ma edición**. Construido con una arquitectura moderna, desacoplada y 100% local (sin dependencia de APIs de IA externas).

## 🚀 Características principales
- **Motor Determinista:** Análisis basado en Regex y heurísticas para detectar títulos, citas y referencias.
- **Previsualización en tiempo real:** Interfaz limpia en React para ver la estructura antes de exportar.
- **Persistencia Normalizada:** Base de datos relacional con SQLAlchemy y UUIDs.
- **Exportación Profesional:** Generación de archivos `.docx` con tipografía, márgenes e interlineado APA 7 exactos.
- **Contenedorizado:** Listo para desplegar con Docker.

## 📂 Estructura del Proyecto
- `/backend`: FastAPI, SQLAlchemy, Alembic y el Motor de Análisis.
- `/frontend`: React + Vite + Tailwind CSS 4.0.

## 🛠️ Instalación Rápida (Docker)
Si tienes Docker instalado, solo corre:
```bash
docker-compose up --build
```

## 💻 Desarrollo Manual

### Backend
```bash
cd backend
python -m venv venv
# Activar venv y luego:
pip install -r requirements.txt
alembic upgrade head
uvicorn main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## 📘 Guía de Uso
Para que el motor clasifique todo correctamente:
- **Títulos:** Escribir en MAYÚSCULAS o usar numeración (`1.`, `1.1`).
- **Citas Largas:** El sistema detecta automáticamente bloques de >40 palabras.
- **Márgenes:** El sistema aplica automáticamente 2.54cm en todos los lados.

---
Desarrollado con ❤️ para la excelencia académica.
