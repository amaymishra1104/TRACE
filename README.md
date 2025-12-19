# 🔍 TRACE - AI Behavioral Anomaly Detection System

**TRACE** (Threat Recognition and Anomaly Classification Engine) is an AI-powered behavioral anomaly detection system designed for hackathon demonstration. It uses machine learning to identify suspicious user activities in real-time.

## 🎯 Features

- **AI-Powered Detection**: Uses Isolation Forest algorithm to detect anomalies
- **Real-time Analysis**: Instant scoring and classification of user activities
- **Interactive Dashboard**: Beautiful Streamlit-based UI with visualizations
- **REST API**: FastAPI backend for easy integration
- **Simulated Data**: No external datasets required - generates realistic test data
- **Risk Scoring**: Clear 0-100 risk scores for each activity
- **Visual Alerts**: Highlighted anomalous activities with detailed breakdowns

## 🏗️ Architecture

```
TRACE/
├── backend/
│   ├── main.py              # FastAPI server with REST endpoints
│   ├── model.py             # Isolation Forest ML model
│   └── data_generator.py    # Simulated activity data generator
├── frontend/
│   └── app.py               # Streamlit dashboard
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## 🔧 Technology Stack

- **Backend**: FastAPI + Uvicorn
- **ML Algorithm**: Scikit-learn Isolation Forest
- **Frontend**: Streamlit
- **Visualization**: Plotly
- **Data Processing**: Pandas, NumPy

## 📋 Prerequisites

- Python 3.8 or higher
- pip package manager

## 🚀 Installation & Setup

### Step 1: Clone/Download the Project

Navigate to the project directory:
```bash
cd c:\Users\Amay\OneDrive\Pictures\OneDrive\Desktop\python\trace
```

### Step 2: Install Dependencies

Install all required Python packages:
```bash
pip install -r requirements.txt
```

**Note**: If you encounter any issues, try installing in a virtual environment:
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Step 3: Start the Backend Server

Open a terminal and run:
```bash
cd backend
python main.py
```

You should see output indicating:
- Training data generation (500 normal records)
- Model training progress
- Server running on `http://localhost:8000`

**Keep this terminal running!**

The backend will:
1. Generate 500 normal activity records as training data
2. Train the Isolation Forest model
3. Start the FastAPI server on port 8000

You can verify the backend is working by visiting:
- API Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

### Step 4: Start the Frontend Dashboard

Open a **NEW terminal** (keep backend running) and run:
```bash
cd frontend
streamlit run app.py
```

The dashboard will automatically open in your browser at `http://localhost:8501`

If it doesn't open automatically, manually navigate to `http://localhost:8501`

## 🎮 How to Use

### Using the Dashboard

1. **Check Connection**: The dashboard will automatically verify backend connectivity
   
2. **Generate Activity Data**:
   - Use the sidebar sliders to configure:
     - Number of normal activities (10-50)
     - Number of anomalous activities (0-10)
   - Click "🔄 Generate & Analyze"

3. **View Results**:
   - **Summary Metrics**: Total activities, normal/anomalous counts, risk scores
   - **Security Alerts**: Detailed breakdown of each anomaly detected
   - **Visual Analytics**: Interactive charts showing risk distribution and patterns
   - **Activity Log**: Complete table with all activities (color-coded)

4. **Download Results**: Click "Download Results as CSV" to export data

### Understanding the Results

- **Risk Score**: 0-100 scale (higher = more suspicious)
- **Label**: NORMAL or ANOMALOUS
- **Color Coding**:
  - 🟢 Green = Normal activity
  - 🔴 Red = Anomalous activity

### Risk Levels

- 🔴 **CRITICAL** (80-100): Highly suspicious, immediate investigation
- 🟡 **HIGH** (60-80): Suspicious pattern detected
- 🟠 **MODERATE** (40-60): Minor deviation from normal

## 📊 What Gets Detected?

The system analyzes these behavioral features:
- **Transaction Amount**: Unusually high/low transactions
- **Session Duration**: Abnormal session lengths
- **Action Frequency**: Unusual number of actions
- **Location**: Suspicious or unknown locations
- **Login Time**: Login during unusual hours (e.g., 2 AM)

### Example Anomalies

- Transaction of $800 (normal baseline: $150 ± $50)
- Login from "Unknown" or "Proxy Server" location
- 80 actions in a session (normal baseline: 15 ± 5)
- Login at 3:00 AM (normal hours: 9 AM - 6 PM)

## 🔌 API Endpoints

### Generate Data
```bash
POST http://localhost:8000/generate_data
Body: {"normal_count": 20, "anomaly_count": 3}
```

### Detect Anomalies
```bash
POST http://localhost:8000/detect
Body: [{"user_id": "USER_1234", "login_time": "2025-12-20 14:30:00", ...}]
```

### Health Check
```bash
GET http://localhost:8000/health
```

### Model Info
```bash
GET http://localhost:8000/model_info
```

## 🧪 Testing the System

### Quick Test

1. Start both backend and frontend
2. Set sliders to: 15 normal, 5 anomalous
3. Click "Generate & Analyze"
4. Observe the 5 anomalous activities highlighted in red
5. Check their risk scores (should be >60)

### API Testing with curl (PowerShell)

Generate data:
```powershell
Invoke-WebRequest -Uri "http://localhost:8000/generate_data" -Method POST -ContentType "application/json" -Body '{"normal_count": 10, "anomaly_count": 2}'
```

Check health:
```powershell
Invoke-WebRequest -Uri "http://localhost:8000/health" -Method GET
```

## 🐛 Troubleshooting

### Backend Issues

**Problem**: "Address already in use"
```bash
# Kill process on port 8000
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

**Problem**: "Module not found"
```bash
# Ensure you're in the right directory and dependencies are installed
pip install -r requirements.txt
```

### Frontend Issues

**Problem**: "Connection refused" or "Backend server is not running"
- Ensure backend is running on port 8000
- Check `http://localhost:8000/health` in browser

**Problem**: Streamlit port already in use
```bash
# Use a different port
streamlit run app.py --server.port 8502
```

### Data Issues

**Problem**: No anomalies detected
- Increase anomaly count slider
- Regenerate data (click button again)

## 📁 File Descriptions

### Backend Files

**`backend/main.py`**
- FastAPI server initialization
- REST API endpoints (/generate_data, /detect, /health)
- Request/response models
- Automatic model training on startup

**`backend/model.py`**
- AnomalyDetector class with Isolation Forest
- Data preprocessing (encoding, scaling)
- Training and prediction functions
- Anomaly scoring and labeling

**`backend/data_generator.py`**
- ActivityDataGenerator class
- Normal behavior simulation
- Anomalous pattern injection
- Mixed dataset generation

### Frontend Files

**`frontend/app.py`**
- Streamlit dashboard UI
- Backend API integration
- Interactive visualizations (Plotly)
- Summary metrics and alerts
- Data table with color coding

## 🎓 How It Works

### 1. Training Phase (Startup)
```
Generate 500 normal activities → Train Isolation Forest → Ready for detection
```

### 2. Detection Flow
```
User clicks Generate → Backend creates mixed data → Model scores each activity → 
Frontend displays results with visualizations
```

### 3. Isolation Forest Algorithm
- Builds decision trees on training data
- Isolates anomalies (they require fewer splits)
- Computes anomaly score based on path length
- Lower score = more anomalous (inverted to risk score)

## 🎯 Demo Scenarios

### Scenario 1: Normal Day
- Set: 30 normal, 0 anomalous
- Result: All green, low risk scores

### Scenario 2: Security Breach
- Set: 10 normal, 5 anomalous
- Result: 5 red alerts with high risk scores

### Scenario 3: Mixed Activity
- Set: 20 normal, 3 anomalous
- Result: Realistic mix showing detection capability

## 🚀 Future Enhancements

For production deployment, consider:
- Real database integration (PostgreSQL, MongoDB)
- User authentication and authorization
- Historical data tracking and trends
- Email/SMS alerts for critical anomalies
- More sophisticated ML models (LSTM, Autoencoders)
- Real-time streaming data processing
- Multi-tenant support
- A/B testing different detection thresholds

## 📝 Notes

- This is a **DEMO PROTOTYPE** for hackathon/educational purposes
- Uses **simulated data** - not intended for production use
- Model is trained on startup with synthetic normal behavior
- Risk scores are normalized for easy interpretation
- All data is ephemeral (not persisted to disk)

## 🤝 Contributing

This is a hackathon demo project. Feel free to extend it with:
- Additional behavioral features
- Different ML algorithms
- Enhanced visualizations
- Real-time streaming
- Integration with actual systems

## 📄 License

This is a demonstration project for educational purposes.

## 🏆 Built For Hackathon

**TRACE** demonstrates core concepts of:
- AI/ML in cybersecurity
- Behavioral analytics
- Anomaly detection systems
- Full-stack development
- API design
- Data visualization

---

## ⚡ Quick Start Summary

```bash
# Terminal 1 - Backend
cd backend
python main.py

# Terminal 2 - Frontend
cd frontend
streamlit run app.py

# Open browser to http://localhost:8501
# Click "Generate & Analyze"
# View detected anomalies!
```

---

**Built with ❤️ for anomaly detection and cybersecurity awareness**
