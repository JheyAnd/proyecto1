# APA 7 Deterministic Formatter (Backend)

Este es un motor de análisis léxico profesional para la estructuración de documentos bajo la norma APA 7ma edición.

## 🚀 Portabilidad con Docker

Para llevar este proyecto a otro computador, solo necesitas tener instalado **Docker** y **Docker Compose**.

### Pasos para iniciar:
1. Clona o copia esta carpeta en el nuevo computador.
2. Abre una terminal en la carpeta `backend`.
3. Ejecuta el comando:
   ```bash
   docker-compose up --build
   ```
4. ¡Listo! La API estará disponible en `http://localhost:8000`.

## 🛠️ Desarrollo Local (Sin Docker)
Si prefieres no usar Docker:
1. Crea un entorno virtual: `python -m venv venv`.
2. Activa el entorno e instala dependencias: `pip install -r requirements.txt`.
3. Ejecuta las migraciones de base de datos: `alembic upgrade head`.
4. Inicia el servidor: `uvicorn main:app --reload`.

## 📊 Arquitectura
- **Motor:** Basado en Regex estáticos (`analyzer.py`).
- **Base de Datos:** SQLite (archivo local `apa_formatter.db`) con SQLAlchemy.
- **Migraciones:** Gestionadas por Alembic.
