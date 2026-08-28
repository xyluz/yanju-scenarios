from fastapi import FastAPI

app = FastAPI()

ITEMS = [
    {"id": 1, "name": "widget"},
    {"id": 2, "name": "gadget"},
]


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/items")
def items() -> list[dict[str, object]]:
    return ITEMS
