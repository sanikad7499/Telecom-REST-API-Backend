def register(client,email="test@example.com"):
    return client.post("/auth/register",json={"email":email,"password":"Password123"})
def token(client):
    register(client)
    return client.post("/auth/login",json={"email":"test@example.com","password":"Password123"}).json()["access_token"]
def test_health(client): assert client.get("/health").status_code==200
def test_register_login_me(client):
    assert register(client).status_code==201
    r=client.post("/auth/login",json={"email":"test@example.com","password":"Password123"}); assert r.status_code==200
    assert client.get("/auth/me",headers={"Authorization":"Bearer "+r.json()["access_token"]}).status_code==200
def test_duplicate_register(client):
    register(client); assert register(client).status_code==409
def test_invalid_login(client): assert client.post("/auth/login",json={"email":"x@example.com","password":"bad"}).status_code==401
def test_plans_public_and_compare_validation(client):
    assert client.get("/plans").status_code==200
    assert client.get("/plans/compare?ids=1").status_code==422
def test_unauthorized_plan_write(client): assert client.post("/plans",json={"name":"x","price":1,"validity_days":1,"data_gb":1}).status_code==401
def test_refresh_rejects_invalid(client): assert client.post("/auth/refresh",json={"refresh_token":"bad"}).status_code==401
