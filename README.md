# BidShield – Intelligent Ad Traffic Quality & Budget Protection System

BidShield is an intelligent advertising traffic monitoring platform designed to identify suspicious ad activity, detect potential budget wastage, and provide actionable campaign insights.

It combines event-stream processing, traffic anomaly detection, campaign budget monitoring, and AI-generated investigation explanations in a unified dashboard.


## Live Demo

- **Live Frontend:** https://bidshield-sigma.vercel.app/
- **Backend API Documentation:** https://bidshield-backend-bc4s.onrender.com/docs
- **GitHub Repository:** https://github.com/Aditib07/BidShield
- 
## Key Features

- **Ad Event Processing:** Processes simulated advertising impressions, clicks, and conversions.
- **Traffic Anomaly Detection:** Identifies repeated clicks from the same user and IP address within a configurable five-minute window.
- **Budget Monitoring:** Tracks campaign spending and identifies abnormal spending patterns and budget overruns.
- **Real-Time Event Streaming:** Uses Apache Kafka to stream advertising events for processing.
- **Persistent Storage:** Stores campaign events and traffic alerts in PostgreSQL.
- **AI-Powered Investigation:** Integrates Gemini API to generate explanations and suggested investigation steps for suspicious traffic.
- **Interactive Dashboard:** Displays campaign metrics, recent events, alerts, and AI-generated insights.

## System Architecture

```mermaid
flowchart TD
    A[Ad Event Simulator] --> B[Apache Kafka]
    B --> C[Python Event Consumer]
    C --> D[Traffic Anomaly Detection]
    C --> E[Campaign Budget Monitoring]
    D --> F[PostgreSQL]
    E --> F
    F --> G[FastAPI Backend]
    G --> H[React Dashboard]
    G --> I[Gemini AI]
    I --> H
```

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React.js, JavaScript, CSS |
| Backend | Python, FastAPI |
| Event Streaming | Apache Kafka |
| Database | PostgreSQL |
| AI Integration | Gemini API |
| Testing | Pytest |
| Development Tools | Git, GitHub, Docker, VS Code |

## Project Structure

```text
BidShield/
├── backend/
│   ├── ai/
│   ├── app/
│   ├── detection/
│   ├── kafka_service/
│   ├── simulator/
│   ├── tests/
│   ├── requirements.txt
│   └── init_db.py
├── docker/
│   └── docker-compose.yml
├── frontend/
│   ├── public/
│   └── src/
└── README.md
```

## Local Setup

### 1. Start PostgreSQL and Kafka

```bash
docker compose -f docker/docker-compose.yml up -d
```

### 2. Configure the Backend

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file inside the backend folder:

```env
DATABASE_URL=your_database_connection_string
GEMINI_API_KEY=your_gemini_api_key
```

Initialize the database:

```bash
python init_db.py
```

Start the API:

```bash
uvicorn app.main:app --reload
```

API documentation: `http://127.0.0.1:8000/docs`

### 3. Start the Frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local dashboard at `http://localhost:5173`.

## Testing

Run the backend test suite from the backend directory:

```bash
pytest -v
```

## API Endpoints

| Endpoint | Purpose |
|---|---|
| `/` | API status |
| `/events` | Retrieve advertising events |
| `/traffic-analysis` | Analyse suspicious traffic |
| `/budget-analysis` | Retrieve campaign budget analysis |
| `/alerts` | Retrieve traffic alerts |
| `/ai-explanation/{alert_id}` | Generate an AI investigation explanation |

## Notes

- This project uses simulated advertising campaign data for demonstration.
- Campaign spending values in the demo are represented in USD.
- Traffic detection uses a configurable click threshold and time window.
- The project is a demonstration prototype; its detection rules and streaming state can be extended for production-scale workloads.

## Author

**Aditi Barge**

GitHub: [Aditib07](https://github.com/Aditib07)
