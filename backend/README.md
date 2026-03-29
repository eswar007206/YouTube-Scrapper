# YouTube Data Weaver - Backend

Python FastAPI backend with modular architecture.

## Structure
```
backend/
├── app/
│   ├── api/          # API Routes
│   ├── services/     # Business Logic
│   ├── youtube/      # YouTube API Client Modules
│   ├── output/       # File Generation
│   ├── config.py     # Configuration
│   ├── quota_manager.py # API Key Rotation
│   └── state.py      # In-memory State
└── output/           # Generated Files
```

## Setup

1. **Virtual Environment**
   ```powershell
   cd backend
   python -m venv venv
   .\venv\Scripts\activate
   ```

2. **Dependencies**
   ```powershell
   pip install -r requirements.txt
   ```

3. **Environment Variables**
   Copy `.env.example` to `.env` and add your YouTube API keys.

## Running

Run from the `backend` directory:

```powershell
uvicorn app.main:app --reload
```

Server: **http://localhost:8000**
Docs: **http://localhost:8000/docs**

## Quota Management
- Uses 5 API keys with rotation.
- Limits usage to **65%** of daily quota for safety.
- Tracks costs per operation (Search: 100, Video: 1, etc.)
