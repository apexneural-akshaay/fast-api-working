# 🚀 Quick Start Guide - AI Website Builder

## Step 1: Setup Backend

```bash
# Navigate to backend directory
cd backend

# Create virtual environment (if not exists)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt
```

## Step 2: Setup Frontend

```bash
# Navigate to frontend directory (from project root)
cd frontend

# Install Node.js dependencies
npm install
```

## Step 3: Configure API Keys

Create a `.env` file in the `backend/` directory:

```bash
cd backend
# Create .env file
```

Add these to `.env`:
```env
# Gemini API Key (required for image generation)
GEMINI_API_KEY=your_gemini_api_key_here

# Optional: Multiple Gemini keys (comma-separated)
GEMINI_API_KEYS=key1,key2,key3,key4

# OpenRouter API Key (required for Claude/website generation)
OPENROUTER_API_KEY=your_openrouter_api_key_here

# Optional: Specify Claude model
OPENROUTER_MODEL=anthropic/claude-3.5-sonnet
```

## Step 4: Run the Application

### Option A: Integrated Startup (Recommended)
```bash
# From project root directory
python start_app.py
```

### Option B: Manual Startup (Two Terminals)

**Terminal 1 - Backend:**
```bash
cd backend
venv\Scripts\activate  # Windows
python app.py
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

## Step 5: Access the Application

- **Frontend**: Open http://localhost:5173 in your browser
- **Backend API**: http://localhost:5000

## ✅ You're Ready!

The application will start both servers automatically. You'll see:
- Backend logs in the console
- Frontend will be available at http://localhost:5173

Press `Ctrl+C` to stop both servers.

