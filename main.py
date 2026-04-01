from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError
import logging
from src.domain.schemas import ChatRequest, ChatResponse
from src.services.chat_service import ChatService
from src.infrastructure.context_loader import ContextLoader
from src.infrastructure.web_frontend import get_webchat_html

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Cargar contexto al iniciar
try:
    context = ContextLoader.load_full_context()
    chat_service = ChatService(context)
except Exception as e:
    logger.error(f"Error al cargar contexto: {e}")
    raise

app = FastAPI(title="API Cafetería Selecto Granos")

# Habilitar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/webchat", response_class=HTMLResponse)
def webchat():
    return get_webchat_html()

@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        response = chat_service.respond(request)
        return response
    except ValidationError as e:
        logger.error(f"Error de validación: {e}")
        raise HTTPException(status_code=400, detail="Datos de entrada inválidos")
    except Exception as e:
        logger.error(f"Error interno: {e}")
        raise HTTPException(status_code=500, detail="Error interno del servidor")