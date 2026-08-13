# SHADOWNET — College AI Early-Warning Platform

> **Tagline**: *"Detect problems before they become complaints."*

SHADOWNET is an AI-powered college problem early-warning system. Instead of waiting for students to officially complain, the system collects anonymous weak signals from students and analyzes patterns to identify developing campus issues proactively.

---

## Tech Stack

### Frontend
- **Framework**: React + TypeScript + Vite
- **UI Library**: Material UI (MUI v6)
- **Routing**: React Router v6
- **Charts**: Recharts
- **HTTP Client**: Axios
- **Authentication & Database**: Firebase Auth & Firestore (structure initialized via environment variables)

### Backend
- **Framework**: Python FastAPI
- **Server**: Uvicorn
- **Validation**: Pydantic v2

---

## Directory Structure

```
shadownet/
├── frontend/
│   ├── src/
│   │   ├── assets/
│   │   ├── components/       # Logo, NavBar, Sidebar
│   │   ├── layouts/          # PublicLayout, AdminLayout
│   │   ├── pages/            # Home, Student & Admin pages
│   │   ├── routes/           # React Router configuration
│   │   ├── services/         # Axios API & Firebase initializers
│   │   ├── types/            # Signal, Problem & Auth TypeScript types
│   │   ├── theme/            # MUI custom theme
│   │   └── App.tsx
│   ├── .env.example
│   ├── package.json
│   └── vite.config.ts
│
├── backend/
│   ├── app/
│   │   ├── api/              # health, signals, problems routers
│   │   ├── models/           # Pydantic schemas
│   │   ├── services/         # Service layer stubs
│   │   ├── ml/               # Reserved for AI/ML modules
│   │   ├── utils/            # Utilities
│   │   └── main.py           # FastAPI entry point
│   ├── .env.example
│   ├── requirements.txt
│   └── README.md
│
└── README.md
```

---

## Frontend Routes

| Path | Page | Description |
|------|------|-------------|
| `/` | Home | Platform intro, how it works & monitored categories |
| `/student` | Student Dashboard | Quick actions & anonymous notice |
| `/student/submit` | Submit Signal | Form to submit weak signals anonymously |
| `/student/signals` | My Submitted Signals | Session receipts list |
| `/admin/login` | Admin Login | Admin authentication entry |
| `/admin` | Admin Dashboard | System status, metrics & live monitor |
| `/admin/problems` | Detected Problems | AI-flagged problem clusters |
| `/admin/problems/:id` | Problem Details | Deep dive into signal clusters |
| `/admin/analytics` | Analytics | Signal volume & timeline charts |
| `/admin/settings` | Settings | Sensitivity thresholds & Firebase config |

---

## Running the Application

### 1. Run Backend
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --port 8000
```
Verify health check at: [http://localhost:8000/api/health](http://localhost:8000/api/health)

### 2. Run Frontend
```bash
cd frontend
npm install
npm run dev
```
Access app at: [http://localhost:5173](http://localhost:5173)
