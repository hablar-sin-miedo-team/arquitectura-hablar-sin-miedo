"""Lee las variables de entorno desde el archivo .env de la raíz del repositorio."""

import os
from pathlib import Path

from dotenv import load_dotenv

RAIZ_REPO = Path(__file__).resolve().parents[4]
load_dotenv(RAIZ_REPO / ".env")

# Invitados nuevos por hora desde una misma IP (RN-36). Se puede cambiar en Render.
INVITADOS_POR_HORA = int(os.getenv("INVITADOS_POR_HORA") or 50)

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
HF_TOKEN = os.getenv("HF_TOKEN", "")
DATABASE_URL = os.getenv("DATABASE_URL", "")
# Supabase Storage, para los audios. Sin ellas, se guardan en 3-hexagonal/backend/.audios/
SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_SECRET_KEY = os.getenv("SUPABASE_SECRET_KEY", "")
