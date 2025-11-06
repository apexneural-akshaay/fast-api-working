# AI Website Builder - Frontend

React + Vite frontend for the AI Website Builder application.

## Features

- **Live Code Editor**: Monaco editor with syntax highlighting
- **WebContainer Preview**: Real-time preview using WebContainer API
- **AI-Powered Editing**: Natural language instructions to modify React components
- **Image Generation**: Generate images with Google Gemini
- **Modern UI**: Built with Tailwind CSS and Lucide icons

## Tech Stack

- **React 18** - UI library
- **Vite** - Build tool and dev server
- **React Router** - Client-side routing
- **Monaco Editor** - Code editor
- **WebContainer** - In-browser Node.js runtime
- **Tailwind CSS** - Styling
- **Axios** - HTTP client
- **Lucide React** - Icons

## Setup

### 1. Install Dependencies

```bash
cd frontend
npm install
```

### 2. Configure Backend URL

The backend URL is configured in `src/config.js`. Default is `http://localhost:5000`.

### 3. Run Development Server

```bash
npm run dev
```

The app will start at `http://localhost:5173`

## Project Structure

```
frontend/
├── src/
│   ├── main.jsx              # Entry point
│   ├── App.jsx               # Router setup
│   ├── index.css             # Global styles with Tailwind
│   ├── config.js             # Configuration
│   ├── pages/
│   │   ├── Home.jsx          # Landing page
│   │   └── Builder.jsx       # Main builder interface
│   ├── components/
│   │   ├── EditablePage.jsx  # Default editable component
│   │   ├── Editor.jsx        # Monaco editor wrapper
│   │   ├── PreviewFrame.jsx  # WebContainer preview iframe
│   │   ├── ImageGallery.jsx  # Image gallery display
│   │   └── Loader.jsx        # Loading spinner
│   └── hooks/
│       └── useWebContainer.js # WebContainer initialization
├── index.html
├── package.json
├── vite.config.js
├── tailwind.config.js
└── postcss.config.js
```

## Pages

### Home (`/`)
- Landing page with description
- Input field for initial prompt
- Feature showcase
- "Start Building" button

### Builder (`/builder`)
- Main application interface
- Three tabs: Code, Preview, Images
- Prompt input for AI instructions
- Live editing and preview

## Components

### EditablePage.jsx
The single React component that gets edited by AI. This is the only file that changes based on user prompts.

### Editor.jsx
Monaco editor wrapper with:
- Dark theme
- JavaScript/JSX syntax highlighting
- Auto-formatting
- Line numbers

### PreviewFrame.jsx
Renders the WebContainer output in an iframe with:
- Loading states
- Error handling
- Automatic reload on code changes

### ImageGallery.jsx
Displays generated images in a responsive grid with:
- Download functionality
- Hover effects
- Image numbering

### Loader.jsx
Reusable loading spinner component.

## Hooks

### useWebContainer.js
Manages WebContainer lifecycle:
- Boots WebContainer on mount
- Mounts Vite project files
- Installs dependencies
- Starts dev server
- Updates EditablePage.jsx when code changes
- Returns preview URL

## Usage Examples

### Code Editing
```
"Create a landing page with a hero section and CTA button"
"Add a navigation bar with logo and menu items"
"Change the background to a gradient from blue to purple"
```

### Image Generation
```
"Generate an image of a futuristic city at sunset"
"Create a picture of a robot holding a skateboard"
"Show me an abstract pattern with blue and gold colors"
```

## WebContainer

The app uses WebContainer to run a full Vite + React dev server in the browser. This allows:
- No backend needed for preview
- Instant hot-reload
- Full npm package support
- Real production-like environment

### WebContainer Files
The hook sets up a complete Vite project with:
- `package.json` with React and Vite
- `vite.config.js` for dev server
- `tailwind.config.js` for styling
- `src/main.jsx` - React entry point
- `src/App.jsx` - Main app component
- `src/EditablePage.jsx` - The editable component
- `src/index.css` - Tailwind imports

## Headers Configuration

The Vite server includes special headers required by WebContainer:
```javascript
'Cross-Origin-Embedder-Policy': 'require-corp'
'Cross-Origin-Opener-Policy': 'same-origin'
```

## Building for Production

```bash
npm run build
```

The build output will be in the `dist/` directory.

## Notes

- WebContainer requires a modern browser with SharedArrayBuffer support
- The preview may take 10-20 seconds to boot initially
- Generated images are fetched from the backend server
- Code changes update the preview automatically via hot-reload

## Troubleshooting

### WebContainer won't boot
- Check browser console for errors
- Ensure you're using HTTPS or localhost
- Verify Cross-Origin headers are set correctly

### Preview not updating
- Check that the backend is running
- Verify the EditablePage.jsx file is being written to WebContainer
- Look for errors in the browser console

### Images not loading
- Ensure backend is running on port 5000
- Check that GEMINI_API_KEY is configured
- Verify the backend static file serving is working

