from typing import Union

from fastapi import FastAPI

app = FastAPI(
    title="Backend API",
    description="Minimal FastAPI application for the backend service.",
    version="0.1.0",
    contact={"name": "Dev Team", "email": "dev@example.com"},
    license_info={"name": "MIT"},
)


@app.get("/", tags=["root"])
def read_root():
    return {"Hello": "World"}


@app.get("/items/{item_id}", tags=["items"])
def read_item(item_id: int, q: Union[str, None] = None):
    return {"item_id": item_id, "q": q}
