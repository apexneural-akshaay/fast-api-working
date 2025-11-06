# 🚀 AI Website Builder - Setup Guide

## 📋 Prerequisites

- **Python 3.8+** (recommended: Python 3.11)
- **Node.js 18+** and **npm**
- **Git** (optional, for version control)

## ⚡ Quick Setup (Recommended)

### 1. Backend Setup
```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Frontend Setup
```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install
```

### 3. Environment Configuration
```bash
# In backend directory, create .env file
cd backend
copy .env.example .env  # Windows
# cp .env.example .env    # Mac/Linux

# Edit .env file and add your API keys:
# ANTHROPIC_API_KEY=your_claude_api_key_here
# GEMINI_API_KEY=your_gemini_api_key_here
```

## 🎯 Running the Application

### Option 1: Integrated Startup (Recommended)
```bash
# From project root directory
python start_app.py
```

### Option 2: Manual Startup
```bash
# Terminal 1 - Backend
cd backend
venv\Scripts\activate  # Windows
python app.py

# Terminal 2 - Frontend  
cd frontend
npm run dev
```

## 📦 Dependencies Overview

### Backend (Python)
- **Flask 3.0.0** - Web framework
- **Flask-CORS 4.0.0** - Cross-origin requests
- **google-genai** - Gemini AI integration
- **anthropic** - Claude AI integration
- **Pillow** - Image processing
- **requests** - HTTP client
- **python-dotenv** - Environment variables

### Frontend (Node.js)
- **React 18.3.1** - UI framework
- **Vite 5.4.2** - Build tool
- **TailwindCSS 3.4.1** - Styling
- **Monaco Editor 4.6.0** - Code editor
- **WebContainer API 1.5.1** - Live preview
- **Axios 1.7.8** - HTTP client

## 🔧 Troubleshooting

### Port Conflicts
```bash
# Clean up ports automatically
python cleanup_ports.py
```

### Missing Dependencies
```bash
# Reinstall backend dependencies
cd backend
pip install -r requirements.txt --force-reinstall

# Reinstall frontend dependencies
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### API Key Issues
1. Make sure `.env` file exists in `backend/` directory
2. Verify API keys are correctly formatted
3. Check API key permissions and quotas

## 🎉 Success!

When setup is complete, visit:
- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:5000

Your AI Website Builder is ready to create amazing websites! 🚀
