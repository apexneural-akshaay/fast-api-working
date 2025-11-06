# AI Professional Website Maker

An AI-powered application that creates complete professional websites from simple ideas. Describe your website, and AI automatically generates relevant images and builds a beautiful website using those images. Built with React, Flask, Claude AI, and Google Gemini.

## Overview

This application allows users to:
- **Create complete websites** from a simple idea description
- **Auto-generate professional images** relevant to your website
- **Chat with AI** to refine and customize your website
- **Upload images** or generate more with AI
- **Preview changes live** in a WebContainer-powered environment
- **Edit code** manually or via natural language

## Features

🎯 **Automatic Website Creation** - Describe your idea, get a complete professional website  
🖼️ **Smart Image Generation** - AI automatically creates relevant, professional images  
💬 **Chat Interface** - Talk to AI to refine and customize your website  
📤 **Image Upload** - Add your own images to the website  
⚡ **Live Preview** - WebContainer runs a full Vite dev server in the browser  
🎨 **Modern UI** - Beautiful interface built with Tailwind CSS  
💻 **Code Editor** - Monaco editor with syntax highlighting  
🔄 **Hot Reload** - Changes update instantly in the preview  

## How It Works

1. **Describe Your Idea** - Tell us about your website (e.g., "Modern coffee shop website")
2. **AI Generates Images** - Gemini automatically creates 4 professional, relevant images
3. **AI Builds Website** - Claude creates a complete website using those images
4. **Customize via Chat** - Chat with AI to add features, change styles, upload images  

## Tech Stack

### Frontend
- React 18 + Vite
- Tailwind CSS
- Monaco Editor
- WebContainer API
- React Router
- Axios

### Backend
- Flask 3.0
- Claude via OpenRouter (anthropic/claude-3.5-sonnet)
- Google Gemini (imagen-4.0)
- Flask-CORS

## Project Structure

```
ai-website-builder/
├── frontend/                 # React + Vite application
│   ├── src/
│   │   ├── pages/           # Home and Builder pages
│   │   ├── components/      # React components
│   │   ├── hooks/           # Custom hooks (WebContainer)
│   │   └── config.js        # Configuration
│   ├── package.json
│   ├── vite.config.js
│   └── README.md
│
├── backend/                  # Flask API server
│   ├── routes/              # API routes
│   │   ├── generate_code.py
│   │   └── generate_image.py
│   ├── utils/               # Utilities
│   │   ├── prompts.py
│   │   └── constants.py
│   ├── static/generated/    # Generated images
│   ├── app.py
│   ├── requirements.txt
│   └── README.md
│
└── README.md                 # This file
```

## Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- npm or yarn

### 1. Clone the Repository

```bash
git clone <repository-url>
cd ai-website-builder
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
# Create a .env file with:
# ANTHROPIC_API_KEY=your_anthropic_key
# GEMINI_API_KEY=your_gemini_key

# Run the server
python app.py
```

Backend will start at `http://localhost:5000`

### 3. Frontend Setup

Open a new terminal:

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

Frontend will start at `http://localhost:5173`

### 4. Open the Application

Navigate to `http://localhost:5173` in your browser.

## Usage

### Creating Your First Website

1. **Go to Home Page** (`http://localhost:5173`)

2. **Describe Your Website Idea:**
   ```
   Example: "A modern coffee shop website with menu, location, and online ordering"
   ```

3. **Click "Create My Website"**
   - AI generates 4 relevant images (~5-10 seconds)
   - AI builds complete website using those images (~5-10 seconds)
   - Automatically opens in Builder with live preview

4. **Your Website is Ready!**
   - Preview tab shows your live website
   - Images tab shows generated images
   - Chat tab shows creation history

### Customizing Your Website

5. **Chat with AI to Make Changes:**
   ```
   Examples:
   - "Add a contact form with name and email"
   - "Change colors to blue and white"
   - "Add a pricing section with 3 tiers"
   - "Create a testimonials section"
   ```

6. **Upload Your Own Images:**
   - Click the blue Upload button (📤)
   - Select image from your computer
   - Image appears in Images tab
   - Use it in your website

7. **Generate More Images:**
   - Click the green Generate button (🪄)
   - AI creates more relevant images
   - Images appear in Images tab

8. **Edit Code Manually:**
   - Go to Code tab
   - Edit JSX directly with Monaco editor
   - Preview updates automatically

### Example Workflows

**Restaurant Website:**
```
1. Home: "Italian restaurant with menu and reservations"
2. AI generates: Food images, restaurant ambiance
3. AI creates: Complete restaurant website
4. You chat: "Add online reservation form"
5. You upload: Restaurant logo
6. Result: Professional restaurant website
```

**Portfolio Website:**
```
1. Home: "Photography portfolio showcasing work"
2. AI generates: Photography-themed images
3. AI creates: Portfolio with gallery sections
4. You chat: "Add testimonials section"
5. You generate: More portfolio images
6. Result: Complete portfolio website
```

## API Endpoints

### POST /create_website
Create a complete professional website from an idea.

**Request:**
```json
{
  "idea": "A modern coffee shop website"
}
```

**Response:**
```json
{
  "code": "export default function EditablePage() { ... }",
  "images": ["/static/generated/image_0.png", ...],
  "success": true
}
```

**Process:**
1. Generates 4 relevant images using Gemini
2. Creates professional website using Claude with those images
3. Returns complete code and image URLs

### POST /edit_component
Edit React component with AI.

**Request:**
```json
{
  "prompt": "Add a blue button",
  "currentCode": "export default function..."
}
```

**Response:**
```json
{
  "code": "export default function...",
  "success": true
}
```

### POST /generate_image
Generate images with Gemini.

**Request:**
```json
{
  "prompt": "A robot on a skateboard"
}
```

**Response:**
```json
{
  "images": ["/static/generated/image_0.png", ...],
  "success": true
}
```

## Configuration

### Backend (.env)
```env
OPENROUTER_API_KEY=your_openrouter_api_key
OPENROUTER_MODEL=anthropic/claude-3.5-sonnet
OPENROUTER_HTTP_REFERRER=http://localhost:5173
OPENROUTER_APP_TITLE=AI Website Maker
GEMINI_API_KEY=your_gemini_api_key
```

### Frontend (src/config.js)
```javascript
export const BACKEND_URL = "http://localhost:5000";
```

## How It Works

### Initial Website Creation:
1. **User Input** → User describes website idea on Home page
2. **Image Generation** → Gemini creates 4 relevant professional images
3. **Website Creation** → Claude builds complete website using those images
4. **Display** → Website opens in Builder with live preview

### Website Customization:
1. **Chat Input** → User chats to modify website
2. **Intent Detection** → System determines if it's code edit or image generation
3. **AI Processing** → 
   - Code edits: Claude updates the React component
   - Image requests: Gemini generates new images
4. **Live Update** → 
   - Code changes are written to WebContainer
   - Images are added to gallery
   - Chat history is updated
5. **Preview** → WebContainer hot-reloads the preview

### Additional Features:
- **Upload**: Users can upload their own images
- **Generate**: Quick button to generate more images
- **Edit**: Manual code editing in Monaco editor

## WebContainer

The application uses WebContainer to run a full Node.js environment in the browser:
- Boots a Vite dev server
- Installs npm packages
- Hot-reloads on code changes
- No backend needed for preview

This enables a true "edit and see" experience without deploying code.

## Development

### Backend Development
```bash
cd backend
python app.py
```

Logs will show all API calls and AI responses.

### Frontend Development
```bash
cd frontend
npm run dev
```

Hot-reload is enabled by default.

## Production Build

### Frontend
```bash
cd frontend
npm run build
```

Output will be in `frontend/dist/`

### Backend
Configure for production:
- Disable Flask debug mode
- Use a production WSGI server (gunicorn, waitress)
- Set proper CORS origins
- Use environment variables for secrets

## Limitations

- WebContainer requires modern browsers with SharedArrayBuffer support
- Initial boot may take 10-20 seconds
- Generated images are stored temporarily in backend
- Only one component (EditablePage.jsx) is edited per session

## Troubleshooting

### WebContainer Issues
- Ensure you're on HTTPS or localhost
- Check Cross-Origin headers in vite.config.js
- Verify browser supports SharedArrayBuffer

### API Errors
- Check that backend is running
- Verify API keys are configured
- Check browser console for error messages

### Preview Not Updating
- Wait for WebContainer to fully boot
- Check browser console for errors
- Refresh the page if needed

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License

## Credits

- **AI Models**: Claude (Anthropic) and Gemini (Google)
- **WebContainer**: StackBlitz
- **UI Icons**: Lucide React
- **Code Editor**: Monaco Editor

## Support

For issues and questions:
- Check the README files in frontend/ and backend/
- Review browser console for errors
- Check that all API keys are configured correctly

---

**Built with ❤️ using AI**

