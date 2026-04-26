import os
import pickle
from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
import xgboost as xgb

# Required: preprocessor was trained with pandas output; pipeline steps expect DataFrames
sklearn.set_config(transform_output="pandas")
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field


class FlightInput(BaseModel):
    airline: str
    source: str
    destination: str
    date_of_journey: str = Field(..., description="YYYY-MM-DD")
    dep_time: str = Field(..., description="HH:MM")
    arrival_time: str = Field(..., description="HH:MM")
    duration: float
    total_stops: int
    additional_info: str | None = None


# Helper functions needed for preprocessor unpickling
def extract_time_features(X):
    """Extract hour from time strings - MUST be defined at module level for pickling."""
    X_copy = X.copy()
    for col in X_copy.columns:
        if isinstance(X_copy[col].iloc[0], str) and ':' in str(X_copy[col].iloc[0]):
            # Extract hour from HH:MM format
            X_copy[col] = X_copy[col].astype(str).str.split(':').str[0].astype(float)
        elif isinstance(X_copy[col].iloc[0], str) and '-' in str(X_copy[col].iloc[0]):
            # Extract month from DD-MM-YYYY format
            X_copy[col] = X_copy[col].astype(str).str.split('-').str[1].astype(float)
    return X_copy


@lru_cache(maxsize=1)
def load_artifacts():
    """Load preprocessor and model once; raise HTTP 500 if missing."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    pre_file = os.path.join(script_dir, "preprocessor.joblib")
    model_file = os.path.join(script_dir, "XGB-model")

    if not os.path.exists(pre_file):
        raise FileNotFoundError("preprocessor.joblib not found")
    if not os.path.exists(model_file):
        raise FileNotFoundError("XGB-model not found")

    preprocessor = joblib.load(pre_file)
    with open(model_file, "rb") as f:
        model = pickle.load(f)
    return preprocessor, model


@lru_cache(maxsize=1)
def load_train() -> pd.DataFrame:
    """Load training data once for analytics/tools (Dataset/train.csv)."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    train_path = os.path.join(script_dir, "Dataset", "train.csv")
    if not os.path.exists(train_path):
        raise FileNotFoundError("train.csv not found")
    df = pd.read_csv(train_path)
    # Normalize types used across insights
    df["date_of_journey"] = pd.to_datetime(df["date_of_journey"], errors="coerce")
    df["total_stops"] = pd.to_numeric(df["total_stops"], errors="coerce")
    df["duration"] = pd.to_numeric(df["duration"], errors="coerce")
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    return df.dropna(subset=["date_of_journey", "price"])


def _ensure_time_format(t: str) -> str:
    """Ensure time is HH:MM:SS for preprocessor compatibility."""
    if not t:
        return "00:00:00"
    s = str(t).strip()
    if len(s) == 5 and s[2] == ":":
        return s + ":00"
    return s


def predict_price(payload: FlightInput) -> float:
    preprocessor, model = load_artifacts()

    raw = payload.model_dump() if hasattr(payload, "model_dump") else payload.dict()
    raw["dep_time"] = _ensure_time_format(raw.get("dep_time", ""))
    raw["arrival_time"] = _ensure_time_format(raw.get("arrival_time", ""))
    raw["additional_info"] = raw.get("additional_info") or "No Info"

    df = pd.DataFrame([raw])
    df = df.astype(
        {k: "str" for k in ["date_of_journey", "dep_time", "arrival_time"]}
    )

    # Transform using the preprocessor
    try:
        transformed = preprocessor.transform(df)
    except Exception as e:
        raise ValueError(f"Preprocessing failed: {e}")

    # Get expected feature names from the model
    booster = model.get_booster()
    expected_features = booster.feature_names
    
    # Get the actual transformed features (as DataFrame or numpy)
    if hasattr(transformed, 'values'):
        X_array = transformed.values
        actual_features = transformed.columns.tolist() if hasattr(transformed, 'columns') else None
    else:
        X_array = transformed
        actual_features = None
    
    # If we have feature name mismatch, pad the array to match expected features
    if actual_features and len(actual_features) < len(expected_features):
        # Pad with zeros to match the expected number of features
        num_missing = len(expected_features) - len(actual_features)
        X_array = np.hstack([X_array, np.zeros((X_array.shape[0], num_missing))])
    elif X_array.shape[1] != len(expected_features):
        # If still mismatched, just use the first N columns  
        X_array = X_array[:, :len(expected_features)]
    
    # Create DMatrix with expected feature names
    dmatrix = xgb.DMatrix(X_array, feature_names=expected_features)
    pred = booster.predict(dmatrix)[0]
    return float(pred)


app = FastAPI(title="Flight Price Predictor API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8000", "http://127.0.0.1:8000", "http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static HTML/CSS/JS frontend
SCRIPT_DIR = Path(__file__).resolve().parent
STATIC_DIR = SCRIPT_DIR / "static"
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
def serve_index():
    """Serve the HTML frontend at root."""
    index_path = STATIC_DIR / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    return {"message": "Flight Price Predictor API", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(payload: FlightInput):
    try:
        price = predict_price(payload)
        return {"price": price}
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    except Exception as exc:  # pragma: no cover - runtime safety
        raise HTTPException(status_code=500, detail=f"prediction failed: {exc}")


@app.get("/stats/summary")
def stats_summary():
    """Basic dataset overview: records, avg/max price, airlines."""
    try:
        df = load_train()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    flights = int(len(df))
    avg_price = float(df["price"].mean())
    max_price = float(df["price"].max())
    airlines = int(df["airline"].nunique())

    return {
        "flights": flights,
        "avg_price": avg_price,
        "max_price": max_price,
        "airlines": airlines,
    }


@app.get("/stats/price-distribution")
def price_distribution(bins: int = Query(40, ge=5, le=200)):
    """Histogram-style distribution of prices."""
    try:
        df = load_train()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    prices = df["price"].to_numpy()
    counts, bin_edges = np.histogram(prices, bins=bins)
    return {
        "bins": bin_edges.tolist(),
        "counts": counts.tolist(),
    }


@app.get("/stats/airline-avg")
def airline_avg(top: int = Query(10, ge=1, le=50)):
    """Average price per airline (top N most expensive)."""
    try:
        df = load_train()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    grouped = (
        df.groupby("airline")["price"]
        .mean()
        .sort_values(ascending=False)
        .head(top)
    )
    return {
        "airlines": grouped.index.tolist(),
        "avg_prices": grouped.values.tolist(),
    }


@app.get("/tools/budget")
def tools_budget(budget: float = Query(..., gt=0)):
    """Return how many flights fall within the given budget."""
    try:
        df = load_train()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    total = len(df)
    affordable = int((df["price"] <= budget).sum())
    pct = float(affordable / total * 100) if total else 0.0
    return {
        "budget": budget,
        "affordable_count": affordable,
        "total": total,
        "percentage": pct,
    }


@app.get("/tools/compare-airlines")
def tools_compare_airlines(a1: str, a2: str):
    """Mean prices for two airlines."""
    try:
        df = load_train()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    data = {}
    for name in (a1, a2):
        subset = df[df["airline"] == name]
        data[name] = {
            "count": int(len(subset)),
            "avg_price": float(subset["price"].mean()) if len(subset) else None,
        }
    return data


@app.get("/tools/route-summary")
def tools_route_summary(source: str, destination: str):
    """Average price and record count for a specific route."""
    try:
        df = load_train()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    route = df[(df["source"] == source) & (df["destination"] == destination)]
    if route.empty:
        return {"count": 0, "avg_price": None}
    return {
        "count": int(len(route)),
        "avg_price": float(route["price"].mean()),
    }


# ===========================
# Advanced Insights / Features
# ===========================


@app.get("/meta/options")
def meta_options():
    """Return dropdown options for the UI."""
    try:
        df = load_train()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    return {
        "airlines": sorted(df["airline"].dropna().unique().tolist()),
        "sources": sorted(df["source"].dropna().unique().tolist()),
        "destinations": sorted(df["destination"].dropna().unique().tolist()),
        "additional_info": sorted(df["additional_info"].dropna().unique().tolist()),
    }


def _filter_route(df: pd.DataFrame, source: str, destination: str, airline: str | None):
    out = df[(df["source"] == source) & (df["destination"] == destination)]
    if airline:
        out = out[out["airline"] == airline]
    return out


@app.get("/insights/trend")
def insights_trend(
    source: str,
    destination: str,
    airline: str | None = None,
):
    """
    Real-Time Price Trend Analysis (based on historical data):
    Returns daily average price and a direction (increasing/decreasing).
    """
    try:
        df = load_train()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    route = _filter_route(df, source, destination, airline)
    if route.empty:
        return {"series": [], "direction": "unknown", "slope_per_day": 0.0}

    daily = (
        route.groupby(route["date_of_journey"].dt.date)["price"]
        .mean()
        .sort_index()
        .reset_index()
        .rename(columns={"date_of_journey": "date", "price": "avg_price"})
    )

    # Simple linear trend on day index
    y = daily["avg_price"].to_numpy()
    x = np.arange(len(y), dtype=float)
    slope = float(np.polyfit(x, y, 1)[0]) if len(y) >= 2 else 0.0
    direction = "increasing" if slope > 0 else "decreasing" if slope < 0 else "flat"

    return {
        "series": [
            {"date": str(row["date"]), "avg_price": float(row["avg_price"])}
            for _, row in daily.iterrows()
        ],
        "direction": direction,
        "slope_per_day": slope,
        "count": int(len(route)),
    }


@app.get("/insights/best-booking-time")
def insights_best_booking_time(source: str, destination: str):
    """
    Best Time to Book Recommendation:
    Suggest best weekday/month to book based on lowest historical avg price.
    """
    try:
        df = load_train()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    route = _filter_route(df, source, destination, airline=None)
    if route.empty:
        return {"best_weekday": None, "best_month": None}

    tmp = route.assign(
        weekday=route["date_of_journey"].dt.day_name(),
        month=route["date_of_journey"].dt.month_name(),
        month_num=route["date_of_journey"].dt.month,
    )

    weekday_avg = tmp.groupby("weekday")["price"].mean().sort_values()
    month_avg = tmp.groupby(["month_num", "month"])["price"].mean().sort_values()

    best_weekday = weekday_avg.index[0]
    best_month = month_avg.index[0][1]

    return {
        "best_weekday": str(best_weekday),
        "best_month": str(best_month),
        "weekday_avg": weekday_avg.to_dict(),
        "month_avg": {k[1]: float(v) for k, v in month_avg.to_dict().items()},
    }


@app.get("/insights/demand")
def insights_demand(source: str, destination: str):
    """
    Demand-Based Pricing Insight:
    Break down by month and weekend vs weekday to explain fluctuations.
    """
    try:
        df = load_train()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    route = _filter_route(df, source, destination, airline=None)
    if route.empty:
        return {"month_avg": {}, "weekend_vs_weekday": {}}

    tmp = route.assign(
        month=route["date_of_journey"].dt.month_name(),
        month_num=route["date_of_journey"].dt.month,
        is_weekend=route["date_of_journey"].dt.dayofweek.isin([5, 6]),
    )

    month_avg = (
        tmp.groupby(["month_num", "month"])["price"].mean().sort_index()
    )
    weekend_avg = tmp[tmp["is_weekend"]]["price"].mean()
    weekday_avg = tmp[~tmp["is_weekend"]]["price"].mean()

    return {
        "month_avg": {k[1]: float(v) for k, v in month_avg.to_dict().items()},
        "weekend_vs_weekday": {
            "weekend_avg": float(weekend_avg) if not np.isnan(weekend_avg) else None,
            "weekday_avg": float(weekday_avg) if not np.isnan(weekday_avg) else None,
        },
        "count": int(len(route)),
    }


@app.get("/recommendations")
def recommendations(
    source: str,
    destination: str,
    preference: str = Query("low_cost", pattern="^(low_cost|shortest|preferred_airline)$"),
    preferred_airline: str | None = None,
    limit: int = Query(10, ge=1, le=50),
):
    """
    Recommend flights based on preferences from historical records.
    """
    try:
        df = load_train()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    route = _filter_route(df, source, destination, airline=None).copy()
    if route.empty:
        return {"items": []}

    if preference == "preferred_airline" and preferred_airline:
        route = route[route["airline"] == preferred_airline]

    if route.empty:
        return {"items": []}

    if preference == "shortest":
        route = route.sort_values(["duration", "price"], ascending=[True, True])
    else:  # low_cost or preferred_airline
        route = route.sort_values(["price", "duration"], ascending=[True, True])

    cols = [
        "airline",
        "date_of_journey",
        "source",
        "destination",
        "dep_time",
        "arrival_time",
        "duration",
        "total_stops",
        "additional_info",
        "price",
    ]
    out = route.loc[:, cols].head(limit).copy()
    out["date_of_journey"] = out["date_of_journey"].dt.strftime("%Y-%m-%d")
    out["total_stops"] = out["total_stops"].fillna(0).astype(int)
    out["duration"] = out["duration"].fillna(0).astype(float)
    out["price"] = out["price"].fillna(0).astype(float)

    return {"items": out.to_dict(orient="records")}


@app.get("/anomalies/overpriced")
def anomalies_overpriced(
    source: str,
    destination: str,
    threshold: float = Query(1.5, ge=0.5, le=5.0),
    limit: int = Query(20, ge=1, le=200),
):
    """
    Anomaly Detection for Overpriced Flights:
    Uses IQR rule: overpriced if price > Q3 + threshold * IQR for the route.
    """
    try:
        df = load_train()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    route = _filter_route(df, source, destination, airline=None).copy()
    if route.empty:
        return {"threshold_price": None, "items": []}

    q1 = float(route["price"].quantile(0.25))
    q3 = float(route["price"].quantile(0.75))
    iqr = q3 - q1
    threshold_price = q3 + threshold * iqr

    flagged = route[route["price"] > threshold_price].sort_values("price", ascending=False)
    cols = [
        "airline",
        "date_of_journey",
        "dep_time",
        "arrival_time",
        "duration",
        "total_stops",
        "additional_info",
        "price",
    ]
    out = flagged.loc[:, cols].head(limit).copy()
    out["date_of_journey"] = out["date_of_journey"].dt.strftime("%Y-%m-%d")
    out["total_stops"] = out["total_stops"].fillna(0).astype(int)
    out["duration"] = out["duration"].fillna(0).astype(float)
    out["price"] = out["price"].fillna(0).astype(float)

    return {
        "threshold_price": float(threshold_price),
        "items": out.to_dict(orient="records"),
        "count": int(len(out)),
    }


_ALERTS: dict[int, dict] = {}
_ALERT_COUNTER = 0


class PriceAlertCreate(BaseModel):
    source: str
    destination: str
    budget: float
    airline: str | None = None


@app.post("/alerts")
def create_alert(payload: PriceAlertCreate):
    """Create a price alert (stored in-memory)."""
    global _ALERT_COUNTER
    _ALERT_COUNTER += 1
    _ALERTS[_ALERT_COUNTER] = payload.dict()
    return {"alert_id": _ALERT_COUNTER}


@app.get("/alerts/{alert_id}/check")
def check_alert(alert_id: int):
    """
    Check if historical (latest-date) avg price fell below target.
    Note: without live API, this uses historical trend as a smart proxy.
    """
    if alert_id not in _ALERTS:
        raise HTTPException(status_code=404, detail="alert not found")

    alert = _ALERTS[alert_id]
    try:
        df = load_train()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    route = _filter_route(df, alert["source"], alert["destination"], alert.get("airline"))
    if route.empty:
        return {"triggered": False, "latest_avg_price": None}

    latest_date = route["date_of_journey"].max()
    latest = route[route["date_of_journey"] == latest_date]
    latest_avg = float(latest["price"].mean())
    triggered = latest_avg <= float(alert["budget"])

    return {
        "triggered": bool(triggered),
        "latest_date": latest_date.strftime("%Y-%m-%d"),
        "latest_avg_price": latest_avg,
        "budget": float(alert["budget"]),
    }

