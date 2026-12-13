# InsightForge AI — AI-Powered Analytics & Decision Intelligence

A portfolio-grade full-stack application built using **Python, FastAPI, React, SQLite, Pandas, and Recharts**.

InsightForge AI transforms uploaded CSV business datasets into an interactive analytics workspace with KPI summaries, data profiling, visualizations, business insights, and an AI-powered analyst.

## What It Demonstrates

- FastAPI REST API development with validation, modular routers, and dependency management.
- CSV file uploads, data profiling, and missing-value analysis.
- Numeric and categorical data summaries using Pandas and NumPy.
- SQLite persistence for dataset metadata and chat history.
- Interactive React dashboard with dataset selection, KPI cards, charts, and chat interface.
- AI provider abstraction supporting OpenAI-compatible APIs and Google Gemini.
- Deterministic rule-based fallback insights when no AI API key is configured.
- Docker and Docker Compose deployment.
- CORS, environment configuration, and basic backend testing.

## Application Screenshots

### 1. Analytics Dashboard

![InsightForge Analytics Dashboard](screenshots/dashboard.png)

### 2. Data Explorer

![InsightForge Data Explorer](screenshots/data-explorer.png)

### 3. AI Analyst

![InsightForge AI Analyst](screenshots/ai-analyst.png)

### 4. Analytics Overview

![InsightForge Analytics Overview](screenshots/analytics-overview.png)

## Architecture

```text
insightforge_ai_analytics/
│
├── backend/              # FastAPI, Pandas, SQLAlchemy, AI service
├── frontend/             # React + Vite dashboard
├── sample_data/          # Example business datasets
├── screenshots/          # Application screenshots
│   ├── dashboard.png
│   ├── data-explorer.png
│   ├── ai-analyst.png
│   └── analytics-overview.png
│
├── docker-compose.yml
├── .env.example
└── README.md
```

## Technologies Used

| Category | Technologies |
|---|---|
| Backend | Python, FastAPI |
| Frontend | React.js, Vite |
| Database | SQLite, SQLAlchemy |
| Data Analytics | Pandas, NumPy |
| Visualization | Recharts |
| Generative AI | OpenAI-compatible API, Google Gemini |
| Deployment | Docker, Docker Compose |
| API Documentation | Swagger UI |

## Run Locally

### 1. Backend Setup

Requires Python 3.11 or later.

```bash
cd backend

python -m venv .venv
```

Activate the virtual environment.

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

**macOS/Linux:**

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create the environment file:

```powershell
copy .env.example .env
```

Start the backend:

```bash
python -m uvicorn app.main:app --reload
```

Backend API: http://127.0.0.1:8000

Swagger Documentation: http://127.0.0.1:8000/docs

### 2. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend: http://localhost:5173

### 3. Load Sample Dataset

Upload `sample_data/sales_performance.csv` through the dashboard.

Alternatively, use the API:

```bash
curl -X POST "http://127.0.0.1:8000/api/datasets/upload" -F "file=@sample_data/sales_performance.csv"
```

## Configure an AI Provider

InsightForge supports optional external AI providers.

Copy `backend/.env.example` to `backend/.env`.

### OpenAI-Compatible API

```env
AI_PROVIDER=openai
AI_API_KEY=your_api_key
AI_MODEL=gpt-4o-mini
AI_BASE_URL=https://api.openai.com/v1
```

### Google Gemini

```env
AI_PROVIDER=gemini
AI_API_KEY=your_gemini_api_key
AI_MODEL=gemini-2.0-flash
```

Without an API key, the application uses its local rule-based analyst.

**Security:** Never commit API keys or sensitive environment variables to GitHub.

## Main API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Check backend health |
| POST | `/api/datasets/upload` | Upload CSV dataset |
| GET | `/api/datasets` | Retrieve datasets |
| GET | `/api/datasets/{dataset_id}/profile` | View dataset profile |
| GET | `/api/datasets/{dataset_id}/insights` | Retrieve analytical insights |
| POST | `/api/datasets/{dataset_id}/ask` | Ask questions about a dataset |
| GET | `/api/datasets/{dataset_id}/chat` | Retrieve chat history |

## Key Learning Outcomes

Through this project, I explored:

- Building full-stack applications using Python and React.
- Designing REST APIs using FastAPI.
- Processing and analyzing business datasets using Pandas and NumPy.
- Creating interactive analytics dashboards and visualizations.
- Integrating external AI providers into applications.
- Understanding dataset context and AI-assisted analytical responses.
- Managing application data using SQLite and SQLAlchemy.
- Configuring Docker-based development environments.
- Connecting frontend components with backend APIs.

## Suggested Interview Walkthrough

1. Explain the overall application architecture.
2. Demonstrate the CSV upload and validation workflow.
3. Explain data profiling and KPI calculations using Pandas.
4. Demonstrate how React communicates with FastAPI.
5. Explain the AI provider abstraction and local fallback mechanism.
6. Discuss possible production improvements.

## Future Improvements

- Natural-language SQL querying.
- AI-powered business recommendations.
- Advanced anomaly detection.
- Time-series forecasting.
- AI agent integration.
- Authentication and role-based access control.
- Cloud storage and scalable data processing.
- Monitoring, logging, and observability.

## Important Limitations

InsightForge AI is an advanced learning and portfolio project, not a production-hardened multi-tenant application.

Before public production deployment, additional security and reliability measures are required, including authentication, upload scanning, file-size restrictions, rate limiting, access controls, secure secret management, and PII governance.

---

**Project:** InsightForge AI — AI-Powered Analytics & Decision Intelligence

**Focus Areas:** AI Engineering | Generative AI | Data Analytics | Python Full-Stack Development | Decision Intelligence