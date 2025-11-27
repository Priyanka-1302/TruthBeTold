# TruthGuardAI - AI-Powered Misinformation Detection System

## 📋 Project Overview

**TruthGuardAI** (also known as TruthBeTold) is an advanced AI-powered misinformation detection system designed for real-time crisis response. It leverages cutting-edge artificial intelligence, natural language processing, and multi-agent systems to identify, verify, and flag misinformation in real-time during emergencies.

The system helps:
- ✅ Detect false, misleading, or unverified claims
- ✅ Provide real-time fact-checking capabilities
- ✅ Support crisis management and emergency response teams
- ✅ Deliver verified, trusted information during critical situations
- ✅ Reduce information spread and public panic

---

## 🏗️ Architecture & Workflow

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

## 🛠️ Tech Stack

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

---

## 📋 Prerequisites

Before you begin, ensure you have the following installed:

### System Requirements
- **Node.js**: v16.0.0 or higher
- **Python**: v3.9 or higher
- **npm**: v8.0.0 or higher
- **Git**: Latest version

### API Keys Required
- **Google Generative AI API Key** - Get it from [Google AI Studio](https://makersuite.google.com/app/apikey)

### Installation Verification
```bash
# Check Node.js version
node --version

# Check npm version
npm --version

# Check Python version
python --version
```

---

## 🚀 Installation & Setup

### Step 1: Clone the Repository
```bash
git clone https://github.com/Priyanka-1302/TruthGuardAI.git
cd TruthGuardAI
```

### Step 2: Backend Setup

#### Create Python Virtual Environment
```bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

#### Install Python Dependencies
```bash
# Install from requirements.txt
pip install -r requirements.txt

# Or install individually
pip install Flask==2.3.3
pip install crewai==0.1.0
pip install google-genai==0.3.0
pip install python-dotenv==1.0.0
```

#### Setup Environment Variables
```bash
# Create .env file in the root directory
# On Windows
copy .env.example .env

# On macOS/Linux
cp .env.example .env
```

Edit `.env` file and add your API keys:
```
GOOGLE_API_KEY=your-google-api-key-here
FLASK_ENV=development
FLASK_DEBUG=True
```

### Step 3: Frontend Setup

#### Install Node Dependencies
```bash
npm install
```

#### Build Frontend (Optional)
```bash
npm run build
```

---

## ▶️ Running the Project

### Option 1: Run Both Frontend & Backend Concurrently (Recommended)

```bash
npm start
```

This will start:
- **Backend**: Flask API on `http://localhost:5001`
- **Frontend**: Vite dev server on `http://localhost:5000`

### Option 2: Run Frontend & Backend Separately

#### Terminal 1 - Start Backend
```bash
# Make sure virtual environment is activated
venv\Scripts\activate  # Windows

# Start Flask server
python app.py
```

#### Terminal 2 - Start Frontend
```bash
npm run dev
```

### Option 3: Production Build

#### Build Frontend
```bash
npm run build
```

#### Run with Production Server
```bash
# Activate virtual environment
venv\Scripts\activate

# Run with Gunicorn
gunicorn -w 4 -b 0.0.0.0:5001 app:app
```

---

## 📁 Project Structure

```
TruthGuardAI/
├── client/                          # Frontend (React + Vite)
│   ├── src/
│   │   ├── components/             # React components
│   │   ├── pages/                  # Page components
│   │   ├── services/               # API services
│   │   ├── styles/                 # CSS/Tailwind styles
│   │   ├── App.tsx                 # Main app component
│   │   └── main.tsx                # Entry point
│   ├── public/                      # Static assets
│   ├── index.html                   # HTML template
│   ├── vite.config.ts              # Vite configuration
│   └── package.json                # Frontend dependencies
│
├── server/                          # Backend (Flask)
│   ├── app.py                      # Flask app entry point
│   ├── ai_agents.py                # CrewAI agents
│   ├── routes/                     # API routes
│   ├── utils/                      # Utility functions
│   ├── models/                     # Database models
│   └── config.py                   # Configuration
│
├── .env                             # Environment variables
├── .env.example                     # Environment template
├── requirements.txt                 # Python dependencies
├── package.json                     # Frontend dependencies
├── package-lock.json               # Locked frontend versions
├── README.md                        # This file
└── start.bat                        # Windows startup script
```

---

## 🔌 API Endpoints

### Main Verification Endpoint

**POST** `/api/verify`
```json
{
  "claim": "The Earth is flat",
  "context": "Scientific discussion",
  "source": "Unknown"
}
```

**Response**:
```json
{
  "claim": "The Earth is flat",
  "verdict": "FALSE",
  "confidence": 0.98,
  "explanation": "Multiple scientific evidences...",
  "sources": ["NASA", "ESA", "Scientific Community"],
  "processingTime": 2.5
}
```

### Health Check

**GET** `/api/health`
```json
{
  "status": "ok",
  "version": "1.0.0"
}
```

---

## 🧪 Testing

### Run Backend Tests
```bash
# Activate virtual environment
venv\Scripts\activate

# Run pytest
pytest tests/

# Run with coverage
pytest tests/ --cov=.
```

### Run Frontend Tests
```bash
npm run test
```

---

## 🐛 Troubleshooting

### Backend Won't Start
```bash
# Check if port 5001 is in use
netstat -ano | findstr :5001

# Clear Python cache
find . -type d -name __pycache__ -exec rm -r {} +

# Reinstall dependencies
pip install --force-reinstall -r requirements.txt
```

### Frontend Won't Start
```bash
# Clear node modules and reinstall
rm -r node_modules package-lock.json
npm install

# Clear Vite cache
rm -r .vite
npm run dev
```

### API Connection Issues
- Ensure backend is running on port 5001
- Check CORS settings in Flask app
- Verify `.env` file has correct API keys

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📝 Environment Variables

Create a `.env` file with the following variables:

```env
# API Keys
GOOGLE_API_KEY=your-google-api-key-here

# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True
FLASK_APP=app.py

# Server Configuration
BACKEND_PORT=5001
FRONTEND_PORT=5000

# Database (if using MongoDB)
MONGODB_URI=mongodb://localhost:27017/truthguardai

# API Configuration
API_TIMEOUT=30
MAX_RETRIES=3
```

---

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 👥 Team & Support

For issues, questions, or suggestions, please open an issue on GitHub or contact the development team.

---

## 🎯 Future Enhancements

- [ ] Real-time misinformation tracking dashboard
- [ ] Mobile application (iOS & Android)
- [ ] Blockchain-based claim verification
- [ ] Multi-language support
- [ ] Advanced sentiment analysis
- [ ] Social media integration
- [ ] WebSocket support for live updates

---

**Last Updated**: November 27, 2025

**Version**: 1.0.0

Happy fact-checking! 🎉#   T r u t h G u a r d A I  
 