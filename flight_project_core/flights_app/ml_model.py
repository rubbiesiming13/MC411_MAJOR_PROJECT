import pandas as pd
import joblib
import os

from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import LabelEncoder
from django.conf import settings


MODEL_DIR = os.path.join(settings.BASE_DIR, "ml_models")
MODEL_PATH = os.path.join(MODEL_DIR, "model.pkl")


# =========================
# TRAIN MODEL
# =========================
def train_model(df):
    df = df.copy()

    # Convert dates safely
    df["departure_date"] = pd.to_datetime(df["departure_date"], errors="coerce")
    df["booking_date"] = pd.to_datetime(df["booking_date"], errors="coerce")

    df = df.dropna(subset=["departure_date", "booking_date", "price"])

    df["days_before"] = (df["departure_date"] - df["booking_date"]).dt.days

    # Remove invalid rows
    df = df[df["days_before"] >= 0]

    # Encoders
    le_airline = LabelEncoder()
    le_route = LabelEncoder()

    df["airline"] = df["airline"].astype(str)
    df["route"] = df["route"].astype(str)

    df["airline_enc"] = le_airline.fit_transform(df["airline"])
    df["route_enc"] = le_route.fit_transform(df["route"])

    X = df[["airline_enc", "route_enc", "days_before"]]
    y = df["price"]

    model = LinearRegression()
    model.fit(X, y)

    os.makedirs(MODEL_DIR, exist_ok=True)

    joblib.dump({
        "model": model,
        "airline_encoder": le_airline,
        "route_encoder": le_route
    }, MODEL_PATH)


# =========================
# PREDICT
# =========================
def predict_price(airline, route, days_before):

    # No model fallback (important fix)
    if not os.path.exists(MODEL_PATH):
        return 500  # base fallback price instead of 0

    data = joblib.load(MODEL_PATH)

    model = data["model"]
    le_airline = data["airline_encoder"]
    le_route = data["route_encoder"]

    # Safety clamp
    days_before = max(0, int(days_before))

    # Handle unknown values safely
    if airline not in le_airline.classes_:
        airline = le_airline.classes_[0]

    if route not in le_route.classes_:
        route = le_route.classes_[0]

    airline_enc = le_airline.transform([airline])[0]
    route_enc = le_route.transform([route])[0]

    X = [[airline_enc, route_enc, days_before]]

    prediction = model.predict(X)[0]

    # Prevent negative prices
    prediction = max(100, prediction)

    return round(float(prediction), 2)

def get_base_price(airline, route):
    route_factor = {
        "Port Moresby - Lae": 1.0,
        "Port Moresby - Madang": 1.1,
        "Port Moresby - Mount Hagen": 1.2,
        "Port Moresby - Goroka": 1.3,
        "Port Moresby - Wewak": 1.4,
    }

    base_route = route_factor.get(route, 1.0)

    if airline == "PNG Air":
        base = 600  # cheaper airline base
        price = base * base_route
        return min(max(price, 500), 1000)

    elif airline == "Air Niugini":
        base = 1200  # premium airline base
        price = base * base_route
        return min(max(price, 1000), 2000)

    else:
        return 800  # fallback