# TruthGuardAI - AI-Powered Misinformation Detection System


## Project Overview

**TruthGuardAI** (also known as TruthBeTold) is an advanced AI-powered misinformation detection system designed for real-time crisis response. It leverages cutting-edge artificial intelligence, natural language processing, and multi-agent systems to identify, verify, and flag misinformation in real-time during emergencies.

The system helps:
- Detect false, misleading, or unverified claims.
- Provide real-time fact-checking capabilities.
- Support crisis management and emergency response teams.
- Deliver verified, trusted information during critical situations.
- Reduce information spread and public panic.

---

## Architecture & Workflow

### System Architecture

```
┌─────────────────────────────────────────────────┐
│           Frontend (React + Vite)               │
│         Port 5000 - User Interface              │
└──────────────────┬──────────────────────────────┘
                   │ HTTP/REST API
                   ▼
┌─────────────────────────────────────────────────┐
│         Backend (Flask + CrewAI)                │
│         Port 5001 - API Server                  │
├─────────────────────────────────────────────────┤
│ ┌──────────────────────────────────────────┐   │
│ │     CrewAI Multi-Agent System            │   │
│ ├──────────────────────────────────────────┤   │
│ │ • Fact Verification Agent                │   │
│ │ • Misinformation Detection Agent         │   │
│ │ • Source Credibility Agent               │   │
│ │ • Report Generation Agent                │   │
│ └──────────────────────────────────────────┘   │
│ ┌──────────────────────────────────────────┐   │
│ │     External Services                    │   │
│ ├──────────────────────────────────────────┤   │
│ │ • Google Generative AI (Claude Haiku)    │   │
│ │ • Fact-Checking APIs                     │   │
│ │ • News Aggregation Services              │   │
│ └──────────────────────────────────────────┘   │
└─────────────────────────────────────────────────┘
```

### Workflow

1. **User Input**: User submits a claim or article for verification
2. **API Request**: Frontend sends data to Flask backend via REST API
3. **CrewAI Processing**: Multi-agent system kicks in:
   - **Fact Verification Agent**: Searches for credible sources
   - **Misinformation Detection Agent**: Identifies false patterns
   - **Source Credibility Agent**: Evaluates source reliability
   - **Report Generation Agent**: Compiles findings
4. **AI Analysis**: Google Generative AI processes information
5. **Response**: Backend returns verification results
6. **Frontend Display**: Results displayed with confidence scores and sources

---

## Tech Stack

### Frontend
- **Framework**: React 18.x with TypeScript
- **Build Tool**: Vite (Lightning-fast build tool)
- **Styling**: Tailwind CSS
- **HTTP Client**: Axios
- **State Management**: React Context API / Redux
- **UI Components**: Custom + Headless UI

### Backend
- **Framework**: Flask 2.3.3
- **AI/ML**: CrewAI (Multi-agent orchestration)
- **LLM Provider**: Google Generative AI (Claude Haiku)
- **Language**: Python 3.9+
- **Environment Management**: python-dotenv

### Database
- **Primary**: MongoDB (for flexible document storage)
- **ORM**: SQLAlchemy (for SQL databases if needed)

### DevOps & Deployment
- **Package Manager**: npm (frontend), pip (backend)
- **Concurrency**: npm-concurrently (run both servers)
- **Production Server**: Gunicorn

