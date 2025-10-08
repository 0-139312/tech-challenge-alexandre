import os

import joblib
import pandas as pd
from dotenv import load_dotenv
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sqlalchemy import create_engine

load_dotenv()

DATABASE_URL = "postgresql+psycopg2://app:changeme@localhost:5433/appdb"
MODEL_DIR = os.path.join(os.path.dirname(__file__), "..", "model")
os.makedirs(MODEL_DIR, exist_ok=True)
MODEL_PATH = os.path.join(MODEL_DIR, "model.joblib")


def load_data():
    engine = create_engine(DATABASE_URL)
    query = "SELECT id, msg, valor FROM messages WHERE msg IS NOT NULL AND valor IS NOT NULL;"
    df = pd.read_sql(query, engine)
    return df


def train_and_save():
    df = load_data()
    if df.empty:
        print("Nenhum dado para treinar. Popule a tabela messages primeiro.")
        return

    X = df["msg"].astype(str)
    y = df["valor"].astype(float)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    pipeline = Pipeline(
        [
            ("tfidf", TfidfVectorizer(max_features=5000, ngram_range=(1, 2))),
            ("reg", Ridge(alpha=1.0)),
        ]
    )

    pipeline.fit(X_train, y_train)

    preds = pipeline.predict(X_test)
    mae = mean_absolute_error(y_test, preds)
    r2 = r2_score(y_test, preds)

    print(f"MAE: {mae:.4f}, R2: {r2:.4f}")

    joblib.dump(pipeline, MODEL_PATH)
    print(f"Modelo salvo em: {MODEL_PATH}")


if __name__ == "__main__":
    train_and_save()
