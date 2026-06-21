"""
Endpoints del recurso 'user'.

  POST   /user                  -> createUser
  POST   /user/createWithArray  -> createUsersWithArrayInput
  POST   /user/createWithList   -> createUsersWithListInput
  GET    /user/login            -> loginUser
  GET    /user/logout           -> logoutUser
  GET    /user/{username}       -> getUserByName
  PUT    /user/{username}       -> updateUser
  DELETE /user/{username}       -> deleteUser
"""
from typing import List

from fastapi import APIRouter, HTTPException, Path, Query

from ..database import get_connection
from ..models import User

router = APIRouter(prefix="/user", tags=["user"])


def _save_user(conn, user: User) -> None:
    conn.execute(
        "INSERT OR REPLACE INTO users (username, id, data) VALUES (?, ?, ?)",
        (user.username, user.id, user.model_dump_json()),
    )


@router.post("", summary="Create user")
def create_user(user: User):
    """Crea un usuario."""
    conn = get_connection()
    _save_user(conn, user)
    conn.commit()
    conn.close()
    return {"code": 200, "type": "success", "message": user.username}


@router.post("/createWithArray", summary="Creates list of users with given input array")
def create_users_with_array_input(users: List[User]):
    """Crea varios usuarios a partir de un arreglo."""
    conn = get_connection()
    for u in users:
        _save_user(conn, u)
    conn.commit()
    conn.close()
    return {"code": 200, "type": "success", "message": "ok"}


@router.post("/createWithList", summary="Creates list of users with given input array")
def create_users_with_list_input(users: List[User]):
    """Crea varios usuarios a partir de una lista."""
    conn = get_connection()
    for u in users:
        _save_user(conn, u)
    conn.commit()
    conn.close()
    return {"code": 200, "type": "success", "message": "ok"}


@router.get("/login", summary="Logs user into the system")
def login_user(
    username: str = Query(..., description="The user name for login"),
    password: str = Query(..., description="The password for login in clear text"),
):
    """Simula el login y devuelve un mensaje de sesion."""
    return f"logged in user session: {username}"


@router.get("/logout", summary="Logs out current logged in user session")
def logout_user():
    """Simula el cierre de sesion."""
    return {"code": 200, "type": "success", "message": "logged out"}


@router.get("/{username}", response_model=User, summary="Get user by user name",
            responses={404: {"description": "User not found"}})
def get_user_by_name(
    username: str = Path(..., description="The name that needs to be fetched")
):
    """Devuelve un usuario por su username."""
    conn = get_connection()
    row = conn.execute(
        "SELECT data FROM users WHERE username = ?", (username,)
    ).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="User not found")
    return User.model_validate_json(row["data"])


@router.put("/{username}", summary="Updated user",
            responses={404: {"description": "User not found"}})
def update_user(username: str, user: User):
    """Actualiza un usuario existente."""
    conn = get_connection()
    exists = conn.execute(
        "SELECT 1 FROM users WHERE username = ?", (username,)
    ).fetchone()
    if exists is None:
        conn.close()
        raise HTTPException(status_code=404, detail="User not found")
    # Mantiene la clave original si el body no trae username
    if user.username is None:
        user.username = username
    conn.execute("DELETE FROM users WHERE username = ?", (username,))
    _save_user(conn, user)
    conn.commit()
    conn.close()
    return {"code": 200, "type": "success", "message": user.username}


@router.delete("/{username}", summary="Delete user",
               responses={404: {"description": "User not found"}})
def delete_user(
    username: str = Path(..., description="The name that needs to be deleted")
):
    """Elimina un usuario por username."""
    conn = get_connection()
    cur = conn.execute("DELETE FROM users WHERE username = ?", (username,))
    conn.commit()
    deleted = cur.rowcount
    conn.close()
    if deleted == 0:
        raise HTTPException(status_code=404, detail="User not found")
    return {"code": 200, "type": "success", "message": "User deleted"}
