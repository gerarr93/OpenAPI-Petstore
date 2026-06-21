"""
Modelos Pydantic que reflejan exactamente los schemas definidos en el
OpenAPI de PetStore (components/schemas).

Cada clase corresponde a un schema del archivo openapi.yaml:
Category, Tag, Pet, Order, User y ApiResponse.
"""
from datetime import datetime
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


# --- Enums (valores cerrados definidos en la especificacion) ------------------

class PetStatus(str, Enum):
    """Estado de la mascota en la tienda."""
    available = "available"
    pending = "pending"
    sold = "sold"


class OrderStatus(str, Enum):
    """Estado de una orden de compra."""
    placed = "placed"
    approved = "approved"
    delivered = "delivered"


# --- Schemas anidados ---------------------------------------------------------

class Category(BaseModel):
    """Categoria de una mascota."""
    id: Optional[int] = None
    name: Optional[str] = None


class Tag(BaseModel):
    """Etiqueta de una mascota."""
    id: Optional[int] = None
    name: Optional[str] = None


# --- Schemas principales ------------------------------------------------------

class Pet(BaseModel):
    """Una mascota a la venta. 'name' y 'photoUrls' son obligatorios."""
    id: Optional[int] = None
    category: Optional[Category] = None
    name: str = Field(..., examples=["doggie"])
    photoUrls: List[str]
    tags: Optional[List[Tag]] = None
    status: Optional[PetStatus] = None

    model_config = {
        "json_schema_extra": {
            "example": {
                "id": 10,
                "name": "doggie",
                "category": {"id": 1, "name": "Dogs"},
                "photoUrls": ["https://example.com/dog.png"],
                "tags": [{"id": 1, "name": "friendly"}],
                "status": "available",
            }
        }
    }


class Order(BaseModel):
    """Una orden de compra de una mascota."""
    id: Optional[int] = None
    petId: Optional[int] = None
    quantity: Optional[int] = None
    shipDate: Optional[datetime] = None
    status: Optional[OrderStatus] = None
    complete: Optional[bool] = False

    model_config = {
        "json_schema_extra": {
            "example": {
                "id": 1,
                "petId": 10,
                "quantity": 1,
                "shipDate": "2024-01-23T04:56:07.000+00:00",
                "status": "placed",
                "complete": False,
            }
        }
    }


class User(BaseModel):
    """Un usuario que compra en la tienda."""
    id: Optional[int] = None
    username: Optional[str] = None
    firstName: Optional[str] = None
    lastName: Optional[str] = None
    email: Optional[str] = None
    password: Optional[str] = None
    phone: Optional[str] = None
    userStatus: Optional[int] = None

    model_config = {
        "json_schema_extra": {
            "example": {
                "id": 1,
                "username": "user1",
                "firstName": "John",
                "lastName": "Doe",
                "email": "john@example.com",
                "password": "12345",
                "phone": "0991234567",
                "userStatus": 1,
            }
        }
    }


class ApiResponse(BaseModel):
    """Respuesta generica (por ejemplo, al subir una imagen)."""
    code: Optional[int] = None
    type: Optional[str] = None
    message: Optional[str] = None
