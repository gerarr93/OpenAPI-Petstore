# PetStore API - FastAPI

Implementación en **Python + FastAPI** de la API **PetStore**, siguiendo el
enfoque **API First** sobre la especificación OpenAPI 3.0 provista en la cátedra.

La API expone los tres recursos de la especificación (`pet`, `store`, `user`),
persiste los datos con **sqlite3** (librería estándar) y documenta todo
automáticamente vía **Swagger UI** y **ReDoc** (incluidos en FastAPI).

---

## Requisitos

- Python 3.10 o superior

## Instalación y ejecución

1. (Recomendado) Crear y activar un entorno virtual:

   **Windows (PowerShell):**
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

   **Linux / macOS:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. Instalar las dependencias:
   ```bash
   pip install -r requirements.txt
   ```

3. Levantar el servidor:
   ```bash
   uvicorn app.main:app --reload
   ```

4. Abrir en el navegador:
   - **Swagger UI:** http://127.0.0.1:8000/docs
   - **ReDoc:** http://127.0.0.1:8000/redoc
   - **Especificación OpenAPI (JSON):** http://127.0.0.1:8000/openapi.json

La primera vez se crea el archivo `app/petstore.db` con datos de ejemplo
(3 mascotas, 2 órdenes, 1 usuario) para poder probar de inmediato.

---

## Estructura del proyecto

```
petstore-fastapi/
├── app/
│   ├── __init__.py
│   ├── main.py            # App FastAPI, monta los routers e inicializa la base
│   ├── database.py        # Conexión sqlite3, creación de tablas y datos semilla
│   ├── models.py          # Modelos Pydantic (schemas del OpenAPI)
│   └── routers/
│       ├── __init__.py
│       ├── pet.py         # Endpoints /pet
│       ├── store.py       # Endpoints /store
│       └── user.py        # Endpoints /user
├── requirements.txt
├── smoke_test.py          # Pruebas rápidas de los endpoints
├── .gitignore
└── README.md
```

---

## Endpoints implementados

### pet
| Método | Ruta | operationId |
|--------|------|-------------|
| POST | `/pet` | addPet |
| PUT | `/pet` | updatePet |
| GET | `/pet/findByStatus` | findPetsByStatus |
| GET | `/pet/findByTags` | findPetsByTags (deprecated) |
| GET | `/pet/{petId}` | getPetById |
| POST | `/pet/{petId}` | updatePetWithForm |
| DELETE | `/pet/{petId}` | deletePet |
| POST | `/pet/{petId}/uploadImage` | uploadFile |

### store
| Método | Ruta | operationId |
|--------|------|-------------|
| GET | `/store/inventory` | getInventory |
| POST | `/store/order` | placeOrder |
| GET | `/store/order/{orderId}` | getOrderById |
| DELETE | `/store/order/{orderId}` | deleteOrder |

### user
| Método | Ruta | operationId |
|--------|------|-------------|
| POST | `/user` | createUser |
| POST | `/user/createWithArray` | createUsersWithArrayInput |
| POST | `/user/createWithList` | createUsersWithListInput |
| GET | `/user/login` | loginUser |
| GET | `/user/logout` | logoutUser |
| GET | `/user/{username}` | getUserByName |
| PUT | `/user/{username}` | updateUser |
| DELETE | `/user/{username}` | deleteUser |

---

## Cómo probar

### Opción A — Swagger UI (recomendado para las capturas)
1. Ir a http://127.0.0.1:8000/docs
2. Expandir un endpoint, "Try it out", completar y "Execute".

### Opción B — curl
```bash
# Listar mascotas disponibles
curl "http://127.0.0.1:8000/pet/findByStatus?status=available"

# Crear una mascota
curl -X POST http://127.0.0.1:8000/pet \
  -H "Content-Type: application/json" \
  -d '{"name":"rex","photoUrls":["http://x/rex.png"],"status":"available"}'

# Obtener una mascota
curl http://127.0.0.1:8000/pet/1

# Inventario
curl http://127.0.0.1:8000/store/inventory
```

### Opción C — pruebas automáticas
```bash
python smoke_test.py
```

---

## Notas de diseño

- **sqlite3 sin ORM:** se usa la librería estándar `sqlite3` tal como pide la
  consigna. Cada entidad se guarda con su id y una columna `data` en JSON
  (cómodo para objetos anidados como `category`, `tags` y `photoUrls`), más
  columnas sueltas (`status`, `name`) para poder filtrar con SQL.
- **Validaciones:** los `enum` de estado (`available/pending/sold`,
  `placed/approved/delivered`), los campos obligatorios (`name`, `photoUrls`) y
  el rango del `orderId` (1 a 5) se validan automáticamente con Pydantic/FastAPI.
- **Manejo de errores:** se devuelven códigos HTTP coherentes (404 cuando no
  existe el recurso, 422 ante validación inválida, etc.) usando `HTTPException`.
- **Base en memoria:** si se prefiere, en `app/database.py` se puede cambiar
  `DB_PATH` por `":memory:"` para usar una base no persistente.
