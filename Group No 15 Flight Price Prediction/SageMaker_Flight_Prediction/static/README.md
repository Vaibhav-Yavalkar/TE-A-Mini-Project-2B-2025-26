# Flight Price Predictor - HTML/CSS/JavaScript Frontend

This is the **pure HTML, CSS, and JavaScript** frontend for the Flight Price Prediction app. No React or Node.js required.

## Structure

- `index.html` - Single-page app with all views (Home, Predict, Analytics, etc.)
- `styles.css` - Same dark dashboard theme as the original React UI
- `app.js` - Vanilla JavaScript for API calls, routing, and charts (Chart.js)

## How to Run

1. **Start the Python FastAPI backend** (from project root):

   ```bash
   python api_server.py
   ```
   Or: `uvicorn api_server:app --reload --host 0.0.0.0 --port 8000`

2. **Open in browser**:
   - http://localhost:8000/ - serves the HTML frontend
   - http://localhost:8000/docs - API documentation

## Features

- **Predict** - Enter flight details and get XGBoost ML price prediction
- **Analytics** - Price distribution histogram, airline comparisons
- **Insights** - Trend analysis, best booking time, demand insights
- **Recommendations** - Get flight recommendations by route/preference
- **Tools** - Budget checker, airline comparison, route explorer
- **Alerts** - Create and check price alerts
- **Overpriced** - Detect overpriced flights (IQR anomaly detection)

## Tech Stack

- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Charts**: Chart.js (CDN)
- **Backend**: Python FastAPI
- **ML**: XGBoost model + preprocessor.joblib
