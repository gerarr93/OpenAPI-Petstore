"""
Endpoints del recurso 'store'.

  GET    /store/inventory        -> getInventory
  POST   /store/order            -> placeOrder
  GET    /store/order/{orderId}  -> getOrderById
  DELETE /store/order/{orderId}  -> deleteOrder
"""
from typing import Dict

from fastapi import APIRouter, HTTPException, Path

from ..database import get_connection, next_id
from ..models import Order

router = APIRouter(prefix="/store", tags=["store"])


@router.get("/inventory", response_model=Dict[str, int],
            summary="Returns pet inventories by status")
def get_inventory():
    """Devuelve un mapa estado -> cantidad de mascotas."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT COALESCE(status, 'unknown') AS status, COUNT(*) AS c "
        "FROM pets GROUP BY status"
    ).fetchall()
    conn.close()
    return {r["status"]: r["c"] for r in rows}


@router.post("/order", response_model=Order, summary="Place an order for a pet")
def place_order(order: Order):
    """Crea una nueva orden. Si no se envia id, se genera automaticamente."""
    conn = get_connection()
    try:
        if order.id is None:
            order.id = next_id(conn, "orders")
        conn.execute(
            "INSERT OR REPLACE INTO orders (id, status, data) VALUES (?, ?, ?)",
            (order.id, order.status.value if order.status else None,
             order.model_dump_json()),
        )
        conn.commit()
    finally:
        conn.close()
    return order


@router.get("/order/{orderId}", response_model=Order,
            summary="Find purchase order by ID",
            responses={404: {"description": "Order not found"}})
def get_order_by_id(
    orderId: int = Path(..., ge=1, le=5,
                        description="ID of order to fetch (valido entre 1 y 5)")
):
    """Devuelve una orden por id. La especificacion limita el id entre 1 y 5."""
    conn = get_connection()
    row = conn.execute("SELECT data FROM orders WHERE id = ?", (orderId,)).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return Order.model_validate_json(row["data"])


@router.delete("/order/{orderId}", summary="Delete purchase order by ID",
               responses={404: {"description": "Order not found"}})
def delete_order(orderId: str = Path(..., description="ID of the order to delete")):
    """Elimina una orden por id."""
    try:
        order_id_int = int(orderId)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid ID supplied")
    conn = get_connection()
    cur = conn.execute("DELETE FROM orders WHERE id = ?", (order_id_int,))
    conn.commit()
    deleted = cur.rowcount
    conn.close()
    if deleted == 0:
        raise HTTPException(status_code=404, detail="Order not found")
    return {"code": 200, "type": "success", "message": "Order deleted"}
