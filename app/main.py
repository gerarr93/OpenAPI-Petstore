"""
Aplicacion principal FastAPI - OpenAPI Petstore.

Monta los tres routers (pet, store, user) e inicializa la base sqlite al
arrancar. La documentacion interactiva queda disponible en:
  - Swagger UI: http://127.0.0.1:8000/docs
  - ReDoc:      http://127.0.0.1:8000/redoc
  - OpenAPI:    http://127.0.0.1:8000/openapi.json
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from .database import init_db
from .routers import pet, store, user


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Se ejecuta una vez al arrancar el servidor
    init_db()
    yield


app = FastAPI(
    title="OpenAPI Petstore",
    description=(
        "Implementacion en Python/FastAPI de la API PetStore, siguiendo el "
        "enfoque API First sobre la especificacion OpenAPI 3.0 provista."
    ),
    version="1.0.0",
    license_info={
        "name": "Apache-2.0",
        "url": "http://www.apache.org/licenses/LICENSE-2.0.html",
    },
    lifespan=lifespan,
)

app.include_router(pet.router)
app.include_router(store.router)
app.include_router(user.router)


@app.get("/", include_in_schema=False)
def root():
    """Redireccion informativa hacia la documentacion."""
    return {"message": "PetStore FastAPI. Documentacion en /docs"}
