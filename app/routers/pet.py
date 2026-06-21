"""
Endpoints del recurso 'pet'.

Implementa las operaciones definidas en el OpenAPI:
  POST   /pet                  -> addPet
  PUT    /pet                  -> updatePet
  GET    /pet/findByStatus     -> findPetsByStatus
  GET    /pet/findByTags       -> findPetsByTags (deprecated)
  GET    /pet/{petId}          -> getPetById
  POST   /pet/{petId}          -> updatePetWithForm
  DELETE /pet/{petId}          -> deletePet
  POST   /pet/{petId}/uploadImage -> uploadFile
"""
import json
from typing import List, Optional

from fastapi import (APIRouter, File, Form, Header, HTTPException, Path, Query,
                     UploadFile)

from ..database import get_connection, next_id
from ..models import ApiResponse, Pet, PetStatus

router = APIRouter(prefix="/pet", tags=["pet"])


def _row_to_pet(row) -> Pet:
    return Pet.model_validate_json(row["data"])


def _status_str(status) -> Optional[str]:
    """Devuelve el status como texto, ya sea enum o str."""
    if status is None:
        return None
    return status.value if hasattr(status, "value") else str(status)


# IMPORTANTE: las rutas /findByStatus y /findByTags se declaran ANTES que
# /{petId} para que FastAPI no intente interpretarlas como un id.

@router.get("/findByStatus", response_model=List[Pet], summary="Finds Pets by status")
def find_pets_by_status(
    status: List[PetStatus] = Query(..., description="Status values to filter by")
):
    """Devuelve las mascotas cuyo estado coincide con alguno de los provistos."""
    wanted = [s.value for s in status]
    placeholders = ",".join("?" * len(wanted))
    conn = get_connection()
    rows = conn.execute(
        f"SELECT data FROM pets WHERE status IN ({placeholders})", wanted
    ).fetchall()
    conn.close()
    return [_row_to_pet(r) for r in rows]


@router.get("/findByTags", response_model=List[Pet], summary="Finds Pets by tags",
            deprecated=True)
def find_pets_by_tags(
    tags: List[str] = Query(..., description="Tags to filter by")
):
    """Devuelve las mascotas que tienen al menos una de las etiquetas dadas."""
    conn = get_connection()
    rows = conn.execute("SELECT data FROM pets").fetchall()
    conn.close()
    result = []
    for r in rows:
        pet = _row_to_pet(r)
        pet_tag_names = {t.name for t in (pet.tags or [])}
        if pet_tag_names & set(tags):
            result.append(pet)
    return result


@router.get("/{petId}", response_model=Pet, summary="Find pet by ID",
            responses={404: {"description": "Pet not found"}})
def get_pet_by_id(petId: int = Path(..., description="ID of pet to return")):
    """Devuelve una unica mascota por su id."""
    conn = get_connection()
    row = conn.execute("SELECT data FROM pets WHERE id = ?", (petId,)).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Pet not found")
    return _row_to_pet(row)


@router.post("", response_model=Pet, summary="Add a new pet to the store")
def add_pet(pet: Pet):
    """Agrega una nueva mascota. Si no se envia id, se genera automaticamente."""
    conn = get_connection()
    try:
        if pet.id is None:
            pet.id = next_id(conn, "pets")
        conn.execute(
            "INSERT OR REPLACE INTO pets (id, name, status, data) VALUES (?, ?, ?, ?)",
            (pet.id, pet.name, _status_str(pet.status),
             pet.model_dump_json()),
        )
        conn.commit()
    finally:
        conn.close()
    return pet


@router.put("", response_model=Pet, summary="Update an existing pet",
            responses={404: {"description": "Pet not found"}})
def update_pet(pet: Pet):
    """Actualiza una mascota existente. Devuelve 404 si el id no existe."""
    if pet.id is None:
        raise HTTPException(status_code=400, detail="Invalid ID supplied")
    conn = get_connection()
    exists = conn.execute("SELECT 1 FROM pets WHERE id = ?", (pet.id,)).fetchone()
    if exists is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Pet not found")
    conn.execute(
        "UPDATE pets SET name = ?, status = ?, data = ? WHERE id = ?",
        (pet.name, _status_str(pet.status),
         pet.model_dump_json(), pet.id),
    )
    conn.commit()
    conn.close()
    return pet


@router.post("/{petId}", summary="Updates a pet in the store with form data",
             responses={404: {"description": "Pet not found"}})
def update_pet_with_form(
    petId: int = Path(...),
    name: Optional[str] = Form(None, description="Updated name of the pet"),
    status: Optional[str] = Form(None, description="Updated status of the pet"),
):
    """Actualiza nombre y/o estado de una mascota usando datos de formulario."""
    conn = get_connection()
    row = conn.execute("SELECT data FROM pets WHERE id = ?", (petId,)).fetchone()
    if row is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Pet not found")
    pet = Pet.model_validate_json(row["data"])
    if name is not None:
        pet.name = name
    if status is not None:
        try:
            pet.status = PetStatus(status)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid status value")
    conn.execute(
        "UPDATE pets SET name = ?, status = ?, data = ? WHERE id = ?",
        (pet.name, _status_str(pet.status),
         pet.model_dump_json(), petId),
    )
    conn.commit()
    conn.close()
    return {"code": 200, "type": "success", "message": str(petId)}


@router.delete("/{petId}", summary="Deletes a pet",
               responses={404: {"description": "Pet not found"}})
def delete_pet(
    petId: int = Path(..., description="Pet id to delete"),
    api_key: Optional[str] = Header(None),
):
    """Elimina una mascota por id."""
    conn = get_connection()
    cur = conn.execute("DELETE FROM pets WHERE id = ?", (petId,))
    conn.commit()
    deleted = cur.rowcount
    conn.close()
    if deleted == 0:
        raise HTTPException(status_code=404, detail="Pet not found")
    return {"code": 200, "type": "success", "message": "Pet deleted"}


@router.post("/{petId}/uploadImage", response_model=ApiResponse,
             summary="uploads an image")
def upload_file(
    petId: int = Path(...),
    additionalMetadata: Optional[str] = Form(None),
    file: UploadFile = File(...),
):
    """Simula la subida de una imagen para una mascota."""
    contents = file.file.read()
    return ApiResponse(
        code=200,
        type="success",
        message=(f"additionalMetadata: {additionalMetadata}\n"
                 f"uploaded {file.filename} ({len(contents)} bytes) for pet {petId}"),
    )
