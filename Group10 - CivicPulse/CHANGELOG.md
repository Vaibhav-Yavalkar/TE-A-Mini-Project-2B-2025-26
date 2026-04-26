# Changelog

All notable changes to this project will be documented in this file.

---
## [0.6.0] - 2026-03-31

### Added
- NLP-based department and urgency classification pipeline using a Logistic Regression model
- `Manage Users` page for Admin accounts to view and oversee platform user details
- `PredictionResultCard` component to surface real-time AI classification feedback upon issue submission
- `AIPredictionBadge` component to visually indicate whether an issue was routed via NLP or CNN

### Changed
- Updated `IssueCard` to conditionally display AI routing and urgency prediction metadata
- Updated `ReportIssuePage` flow to show the AI classification results before redirecting to the feed

---

## [0.5.0] - 2026-03-25

### Added
- Automated email notifications via FastAPI `BackgroundTasks` when an issue is marked as "Resolved"
- `email_service.py` with dynamic HTML template mapping, fallback values, and dynamic urgency color coding
- Hardcoded SMTP configuration for Gmail (Port 587, STARTTLS) to simplify deployment

---

## [0.4.0] - 2026-03-10

### Added
- Admin analytics page with platform-wide KPIs (total, pending, in-progress, resolved, upvotes, geo-tagged count)
- Interactive Leaflet heatmap locked to India bounds, powered by `leaflet.heat` loaded from CDN at runtime
- Department breakdown bar chart, status distribution donut, urgency bar chart, and source pie chart using Recharts
- Recent issues table on analytics page showing last 10 issues with urgency, status, department, and time
- Reddit ingestion pipeline — fetches civic posts from configurable city subreddits (`r/pune`, `r/mumbai`, `r/bangalore`, `r/delhi`) every 15 minutes via FastAPI background scheduler
- Keyword pre-filter and AI department classifier applied to all ingested Reddit posts before DB insertion
- Deduplication via `source_metadata.reddit_id` to prevent duplicate ingestion across runs
- `source_metadata` stored per post: `reddit_id`, `author`, `subreddit`, `original_url`, `score`, `scraped_at`
- Manual Reddit ingestion trigger endpoint `POST /ingest/reddit` (admin only)
- Ingestion status endpoint `GET /ingest/status` returning last run summary
- `GET /issues/mine` endpoint returning only the current user's issues
- `DELETE /issues/{id}` endpoint — owner or admin only, deletes image file from disk on removal
- `GET /me` endpoint added to auth routes returning full profile (email, role, created_at) without password hash

### Changed
- `CitizenFeedPage` refactored into thin wrapper around shared `IssueFeed` component
- `AdminDashboardPage` built on same `IssueFeed` with `isEditable={true}` and no Report button
- `App.jsx` unified all role-based feed routes under `/feed` via `FeedRoute` role-aware wrapper
- Navbar paths normalised — all roles now point to `/feed` eliminating 403 redirect bug
- `IssueCard` source badge upgraded to clickable external link when `source_metadata.original_url` is present

### Fixed
- Heatmap race condition where heat layer rendered before `leaflet.heat` script finished loading
- Admin 403 redirect caused by Navbar linking to `/authority-dashboard` which was authority-gated

---

## [0.3.0] - 2026-03-06

### Added
- `MyPostsPage` showing only the logged-in user's posts with search, stats bar, and delete flow
- `DeleteConfirmModal` portal-rendered confirmation dialog with loading state
- `CitizenProfilePage` with avatar hero, status breakdown bars, department breakdown, recent posts, and account details
- Image lightbox modal on `IssueCard` — expand button on hover opens full image via React portal
- Debounced forward geocoding in `LocationPicker` — address input fetches lat/lng after 800ms silence
- Visual geocoding feedback: spinner while resolving, green checkmark on success, amber warning on failure
- `onDelete` prop on `IssueCard` — renders trash icon only when passed (MyPostsPage), hidden on feed

### Changed
- `IssueCard` image display changed from `object-cover` crop to lightbox pattern
- Upvote state persisted to `localStorage` with key `liked_{issueId}_{username}` to survive page refresh
- `issueService.js` extended with `getMyIssues`, `deleteIssue` exports

### Fixed
- `LocationPicker` was storing `lat: null, lng: null` on manual address input — now resolved via forward geocode
- Upvote count double-incrementing on refresh due to missing localStorage persistence

---

## [0.2.0] - 2026-02-28

### Added
- `CitizenFeedPage` with live data from `GET /issues` replacing mock data
- `useAuth` hook decoding JWT from `localStorage` — no extra API call, no hardcoded user
- `IssueCard` with timestamp formatting via `date-fns`, image URL resolution against API base, upvote toggle
- `ReportIssuePage` with `LocationPicker` (GPS fetch + reverse geocode), `ImageUploadZone`, `UrgencySelector`
- `FilterPanel` with sort, status, urgency, department filters wired to backend query params
- `GET /issues` with pagination, role-scoped filtering (authority sees only their department)
- `PATCH /issues/{id}/status` role-gated to authority and admin
- `POST /issues/{id}/upvote` with toggle logic using `$addToSet` / `$pull` and duplicate prevention
- `GET /issues/heatmap` returning `{ points: [{lat, lng, weight}] }` for geo-tagged issues
- `GET /geocode/forward` and `GET /geocode/reverse` proxying Nominatim (no API key required)
- `POST /issues` accepting `multipart/form-data` with image upload, AI department classification, GeoJSON location
- Static file serving for uploaded images via FastAPI `StaticFiles` mount at `/uploads`
- Navbar updated to read `user.username` from JWT instead of hardcoded name
- `dept` field added to JWT payload for authority users at login

### Fixed
- `user_id` was storing JWT username string instead of real MongoDB `ObjectId` — fixed with DB lookup on every write
- Timestamps showing raw UTC strings — fixed via explicit `.isoformat()` in `serialize()` helper
- Uploaded images not displaying — fixed with `resolveImageUrl()` prefixing relative paths with `API_BASE`

---

## [0.1.0] - 2026-02-20

### Added
- Landing page UI with animated background
- Login and Register pages
- Reusable UI components (`AppBackground`, `Card`)
- Backend connection with MongoDB
- JWT-based authentication system
- Token creation and validation
- Role-based access control (Admin, Authority, Citizen)
- Protected frontend routes
- Backend role validation using dependency system

### Security
- Implemented JWT token expiration handling
- Added role-based authorization checks on backend routes

### Architecture
- Modularized frontend layout components
- Structured backend with auth and route separation