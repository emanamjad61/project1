# React + FastAPI + MongoDB Starter (EC2-ready)

## Overview

- Backend: FastAPI + MongoDB (Motor)
- Frontend: React + Vite
- Deployment: EC2 (Docker recommended) / local dev

## Backend Setup

1. `cd backend`
2. Copy env values:
   - `cp .env.example .env`
   - edit `.env` if needed.
3. Install dependencies:
   - `python -m venv .venv`
   - `source .venv/Scripts/activate` (Windows) or `source .venv/bin/activate` (Linux/Mac)
   - `pip install -r requirements.txt`
4. Run server:
   - `uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`

### API Endpoints
- `GET /api/items`
- `POST /api/items`  (body: `{ "title": "x", "description": "y" }`)
- `PUT /api/items/{id}`
- `DELETE /api/items/{id}`

## Frontend Setup

1. `cd frontend`
2. `npm install`
3. `npm run dev`
4. Open `http://localhost:5173`

## Docker (Optional)

- Backend: `docker build -t fastapi-mongo ./backend && docker run -p 8000:8000 fastapi-mongo`
- Frontend: `docker build -t react-vite ./frontend && docker run -p 5173:5173 react-vite`

## EC2 Deployment (high-level)

1. Launch EC2 instance (Amazon Linux 2023 / Ubuntu)
2. Install Docker + docker-compose
3. Copy project
4. Run with Docker Compose or separate containers

## Notes

- Ensure MongoDB is accessible from EC2 (hosted MongoDB Atlas is easiest).
- Set `MONGODB_URI` in `backend/.env` to your production Mongo URI.
