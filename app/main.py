import logging
from contextlib import asynccontextmanager
from pathlib import Path

import joblib
import pandas as pd
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import func
from sqlalchemy.orm import Session

from .db import SessionLocal
from .models import Message, RawData

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s"
)


app = FastAPI(title="Tech Challenge API", version="0.1.0")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/")
def root():
    return {"message": "Tech Challenge API — Parte 1 pronta"}


@app.get("/health")
def health():
    return {"status": "ok"}


class IngestItem(BaseModel):
    source: str
    data: dict


@app.post("/ingest")
def ingest(item: IngestItem, db: Session = Depends(get_db)):
    try:
        record = RawData(source=item.source, payload=item.data)
        db.add(record)
        db.commit()
        db.refresh(record)
        return {
            "id": record.id,
            "source": record.source,
            "created_at": record.created_at.isoformat(),
        }
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/transform")
def transform(db: Session = Depends(get_db)):
    raws = db.query(RawData).all()
    inserted = []

    for raw in raws:
        if isinstance(raw.payload, dict):
            msg = raw.payload.get("msg")
            valor = raw.payload.get("valor")

            if msg or valor is not None:
                message = Message(raw_id=raw.id, msg=msg, valor=valor)
                db.add(message)
                inserted.append({"raw_id": raw.id, "msg": msg, "valor": valor})

    db.commit()
    return {"inserted": inserted}


@app.get("/messages")
def get_messages(limit: int = 10, offset: int = 0, db: Session = Depends(get_db)):
    messages = db.query(Message).offset(offset).limit(limit).all()
    return [
        {
            "id": m.id,
            "raw_id": m.raw_id,
            "msg": m.msg,
            "valor": m.valor,
            "created_at": m.created_at.isoformat(),
        }
        for m in messages
    ]


@app.get("/messages/{message_id}")
def get_message(message_id: int, db: Session = Depends(get_db)):
    message = db.query(Message).filter(Message.id == message_id).first()
    if not message:
        raise HTTPException(status_code=404, detail="Message not found")
    return {
        "id": message.id,
        "raw_id": message.raw_id,
        "msg": message.msg,
        "valor": message.valor,
        "created_at": message.created_at.isoformat(),
    }


@app.get("/analytics")
def analytics(db: Session = Depends(get_db)):
    try:
        total_msgs = db.query(func.count(Message.id)).scalar()
        avg_valor = db.query(func.avg(Message.valor)).scalar()
        max_valor = db.query(func.max(Message.valor)).scalar()
        min_valor = db.query(func.min(Message.valor)).scalar()

        return {
            "total_mensagens": total_msgs or 0,
            "media_valor": round(avg_valor, 2) if avg_valor is not None else None,
            "maior_valor": max_valor,
            "menor_valor": min_valor,
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


MODEL = None
MODEL_FEATURES = None


def _model_path() -> Path:
    return Path(__file__).resolve().parents[1] / "model" / "model.joblib"


def load_model():
    path = _model_path()
    if not path.exists():
        logging.warning(f"Modelo não encontrado em {path}")
        return None
    try:
        mdl = joblib.load(path)
        logging.info(f"Modelo carregado de {path}")
        return mdl
    except Exception as e:
        logging.exception(f"Erro ao carregar modelo: {e}")
        return None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global MODEL, MODEL_FEATURES
    MODEL = load_model()
    if MODEL is not None:
        MODEL_FEATURES = getattr(MODEL, "feature_names_in_", None)

        if MODEL_FEATURES is None:
            MODEL_FEATURES = ["valor"]

        logging.info(f"Modelo pronto. Features: {MODEL_FEATURES}")
    yield
    logging.info("API finalizada.")


class PredictItem(BaseModel):
    """Predição para 1 instância. Ajuste os campos conforme suas features."""

    valor: float = Field(..., description="Valor numérico usado como feature")


class PredictBatch(BaseModel):
    instances: list[dict] = Field(
        ..., description="Lista de objetos com as mesmas keys das features"
    )


@app.post("/predict")
def predict(item: PredictItem):
    if MODEL is None:
        raise HTTPException(status_code=503, detail="Modelo não carregado")

    features = MODEL_FEATURES or ["valor"]

    data = item.model_dump()
    for f in features:
        if f not in data:
            raise HTTPException(
                status_code=400, detail=f"Feature '{f}' ausente no payload"
            )

        try:
            data[f] = float(data[f]) if data[f] is not None else None
        except Exception:
            raise HTTPException(
                status_code=400, detail=f"Feature '{f}' com tipo inválido"
            )

    try:
        import pandas as pd

        X = pd.DataFrame([data], columns=features)
        preds = MODEL.predict(X)
        pred = float(preds[0])
        return {"prediction": pred}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao prever: {e}")


@app.post("/predict/batch")
def predict_batch(payload: PredictBatch):
    if MODEL is None:
        raise HTTPException(status_code=503, detail="Modelo não carregado")
    features = MODEL_FEATURES or ["valor"]

    df = pd.DataFrame(payload.instances)
    missing = [f for f in features if f not in df.columns]
    if missing:
        raise HTTPException(status_code=400, detail=f"Features ausentes: {missing}")

    X = df[features].astype(float).to_numpy()

    try:
        preds = MODEL.predict(X)

        return {"predictions": [float(p) for p in preds.tolist()]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao prever: {e}")


app.router.lifespan_context = lifespan
