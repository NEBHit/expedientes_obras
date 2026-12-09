from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse, JSONResponse

from starlette.middleware.sessions import SessionMiddleware

import logging

from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from config.auth import AuthMiddleware
from config.settings import settings
from config.security import limiter

from routers.usuario_router import router as usuarioRouter
from routers.estadoExpediente_router import router as estadoExpedienteRouter
from routers.estadoInspeccion_router import router as estadoInspeccionRouter
from routers.inspector_router import router as inspectorRouter
from routers.tipoExpediente_router import router as tipoExpedienteRouter
from routers.tipoObra_router import router as tipoObraRouter
from routers.tipoProfesion_router import router as tipoProfesionRouter
from routers.profesional_router import router as profesionalRouter
from routers.expediente_router import router as expedienteRouter

# ----------------------
# IMPORTAR MODELOS (REGISTRA RELACIONES)
# ----------------------
import models  # registra todos los modelos antes de crear tablas

# ----------------------
# LOGGING
# ----------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s"
)

app = FastAPI(debug=True)

# ----------------------
# RATE LIMITER (Intentos)
# ------------------ ----
app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)

@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request: Request, exc):
    return JSONResponse(
        status_code=429,
        content={"detail": "Demasiados intentos. Intente más tarde."}
    )


# ----------------------
# ERRORES DE VALIDACIÓN FASTAPI
# ----------------------
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):

    print("\n======================================================")
    print("ERROR DE VALIDACIÓN FASTAPI")
    print("URL:", request.url)
    print("METHOD:", request.method)
    print("ERRORES:", exc.errors())
    print("======================================================\n")

    return JSONResponse(
        status_code=422,
        content={
            "detail": exc.errors()
        }
    )
# ----------------------
# AUTH MIDDLEWARE
# ----------------------
app.add_middleware(AuthMiddleware)

# ----------------------
# SESSION
# ----------------------
SESSION_SECRET_KEY = settings.SECRET_KEY

if not SESSION_SECRET_KEY:
    raise RuntimeError("No se encontró la variable SECRET_KEY")

app.add_middleware(
    SessionMiddleware,
    secret_key=SESSION_SECRET_KEY,
    same_site="strict"
)

# ----------------------
# STATIC
# ----------------------
app.mount("/static", StaticFiles(directory="static"), name="static")

# ----------------------
# ROOT
# ----------------------
@app.get("/")
def root():
    return RedirectResponse("/login")

templates = Jinja2Templates(directory="templates")

# ----------------------
# ROUTERS
# ----------------------
app.include_router(usuarioRouter, prefix="", tags=["usuario"])
app.include_router(estadoExpedienteRouter, prefix="", tags=["estadosExpedientes"])
app.include_router(estadoInspeccionRouter, prefix="", tags=["estadosInspecciones"])
app.include_router(inspectorRouter, prefix="", tags=["inspectores"])
app.include_router(tipoExpedienteRouter, prefix="", tags=["tiposExpedientes"])
app.include_router(tipoObraRouter, prefix="", tags=["tiposObras"])
app.include_router(tipoProfesionRouter, prefix="", tags=["tiposProfesiones"])
app.include_router(profesionalRouter, prefix="", tags=["profesionales"])
app.include_router(expedienteRouter, prefix="", tags=["expedientes"])
