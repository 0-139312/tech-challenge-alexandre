# app/main.py
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Tech Challenge API", version="0.1.0")


@app.get("/")
def root():
    return {"message": "Tech Challenge API — pronto"}


@app.get("/health")
def health():
    return {"status": "ok"}


class IngestItem(BaseModel):
    source: str
    data: dict


@app.post("/ingest")
def ingest(item: IngestItem):
    # temporário: apenas retorna o payload (persistiremos depois)
    return {"received": item.dict()}
