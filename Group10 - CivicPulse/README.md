# CivicPulse

A full-stack civic issue reporting platform where citizens report local problems (potholes, power cuts, water leaks), authorities track and resolve them, and admins monitor platform-wide activity with analytics and social media ingestion.

---

## Tech Stack

| Layer     | Technology                              |
|-----------|-----------------------------------------|
| Frontend  | React 18, Vite, Tailwind CSS, Recharts, Leaflet |
| Backend   | FastAPI, Python 3.11+                   |
| Database  | MongoDB (via PyMongo)                   |
| Auth      | JWT (python-jose), bcrypt               |
| Maps      | Leaflet + leaflet.heat (CDN)            |

---

## Project Structure

```
civicpulse/
├── frontend/               # React + Vite app
│   └── src/
│       ├── auth/           # Login, Register, ProtectedRoute
│       ├── components/     # Navbar, IssueCard, IssueFeed, FilterPanel, etc.
│       ├── hooks/          # useAuth (JWT decoder)
│       ├── pages/
│       │   ├── Admin/      # AdminDashboard, AdminAnalyticsPage
│       │   ├── Authority/  # AuthorityDashboard
│       │   └── Citizen/    # CitizenFeedPage, MyPostsPage, ReportIssuePage, CitizenProfilePage
│       └── services/       # api.js, issueService.js, locationService.js
└── backend/                # FastAPI app
    └── app/
        ├── auth/           # jwt_handler.py, password_utils.py
        ├── routes/         # auth_routes.py, issue_routes.py, geocode_routes.py, ingestion_routes.py
        ├── services/       # reddit_ingestion.py
        └── database.py
```

---

## Prerequisites

- Node.js 18+
- Python 3.11+
- MongoDB (local or Atlas)

---

## Setup

### 1. Clone the repo

```bash
git clone https://github.com/your-username/civicpulse.git
cd civicpulse
```

### 2. Backend

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
```

Create a `.env` file in `backend/` using the reference of `.env.example`
```

Start the backend:

```bash
uvicorn app.main:app --reload
```

Backend runs at `http://127.0.0.1:8000`. API docs available at `http://127.0.0.1:8000/docs`.

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:5173`.

---

## First-time Setup

### Create an admin user

1. Register a new account at `http://localhost:5173/register`
2. Open MongoDB Compass (or `mongosh`) and find your user in the `users` collection
3. Change `"role": "citizen"` to `"role": "admin"`
4. Log out and log back in — the new JWT will carry `role: "admin"`

### Seed Reddit data manually

Once logged in as admin, trigger ingestion from the admin dashboard header or via curl:

```bash
curl -X POST http://127.0.0.1:8000/ingest/reddit \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN"
```

---

## User Roles

| Role      | Access                                                         |
|-----------|----------------------------------------------------------------|
| Citizen   | Report issues, view feed, upvote, manage own posts, profile    |
| Authority | View and update status of issues in their assigned department  |
| Admin     | Full feed access, status updates, analytics, Reddit ingestion  |

---

## Key Features

- **Issue reporting** — photo upload, GPS location, auto-classified to department via keyword matching
- **Role-scoped feeds** — authority users see only their department's issues
- **Heatmap** — Leaflet map of India showing issue density weighted by upvotes
- **Reddit ingestion** — automated pipeline pulling civic posts from city subreddits every 15 minutes
- **Analytics dashboard** — department/status/urgency/source charts + recent issues table
- **Upvote system** — toggle upvotes with duplicate prevention and localStorage persistence

---
