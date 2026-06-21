"""Pruebas rapidas de humo con el TestClient de FastAPI."""
import io
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def run():
    # startup (lifespan) inicializa la base
    with TestClient(app) as c:
        # GET pet por id (semilla)
        r = c.get("/pet/1"); assert r.status_code == 200, r.text
        assert r.json()["name"] == "doggie"

        # POST nuevo pet
        new_pet = {"name": "rex", "photoUrls": ["x"], "status": "available"}
        r = c.post("/pet", json=new_pet); assert r.status_code == 200, r.text
        new_id = r.json()["id"]

        # findByStatus
        r = c.get("/pet/findByStatus", params={"status": "available"})
        assert r.status_code == 200, r.text
        assert any(p["id"] == new_id for p in r.json())

        # findByTags (deprecated)
        r = c.get("/pet/findByTags", params={"tags": "friendly"})
        assert r.status_code == 200, r.text

        # PUT update
        upd = {"id": new_id, "name": "rex2", "photoUrls": ["x"], "status": "sold"}
        r = c.put("/pet", json=upd); assert r.status_code == 200, r.text
        assert r.json()["name"] == "rex2"

        # updatePetWithForm
        r = c.post(f"/pet/{new_id}", data={"name": "rex3", "status": "pending"})
        assert r.status_code == 200, r.text

        # uploadImage
        r = c.post(f"/pet/{new_id}/uploadImage",
                   data={"additionalMetadata": "meta"},
                   files={"file": ("a.txt", io.BytesIO(b"hello"), "text/plain")})
        assert r.status_code == 200, r.text

        # 404
        r = c.get("/pet/99999"); assert r.status_code == 404, r.text

        # DELETE
        r = c.delete(f"/pet/{new_id}"); assert r.status_code == 200, r.text

        # store inventory
        r = c.get("/store/inventory"); assert r.status_code == 200, r.text
        assert isinstance(r.json(), dict)

        # place order
        order = {"petId": 1, "quantity": 1, "status": "placed"}
        r = c.post("/store/order", json=order); assert r.status_code == 200, r.text
        oid = r.json()["id"]

        # get order (id<=5)
        r = c.get("/store/order/1"); assert r.status_code == 200, r.text
        # validacion ge/le -> 422
        r = c.get("/store/order/99"); assert r.status_code == 422, r.text

        # delete order
        r = c.delete(f"/store/order/{oid}")
        assert r.status_code in (200, 404), r.text

        # users
        r = c.get("/user/user1"); assert r.status_code == 200, r.text
        u = {"username": "newuser", "firstName": "Ana", "email": "a@b.com"}
        r = c.post("/user", json=u); assert r.status_code == 200, r.text
        r = c.get("/user/newuser"); assert r.status_code == 200, r.text
        r = c.put("/user/newuser", json={"firstName": "Ana2"})
        assert r.status_code == 200, r.text
        r = c.get("/user/login", params={"username": "newuser", "password": "x"})
        assert r.status_code == 200, r.text
        r = c.get("/user/logout"); assert r.status_code == 200, r.text
        r = c.delete("/user/newuser"); assert r.status_code == 200, r.text
        r = c.get("/user/nope"); assert r.status_code == 404, r.text

        # openapi schema
        r = c.get("/openapi.json"); assert r.status_code == 200, r.text

    print("TODOS LOS TESTS PASARON OK")

if __name__ == "__main__":
    run()
