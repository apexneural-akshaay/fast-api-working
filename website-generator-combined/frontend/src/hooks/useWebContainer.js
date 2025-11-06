import { useEffect, useState } from 'react'
import { WebContainer } from '@webcontainer/api'

const files = {
  'package.json': {
    file: {
      contents: JSON.stringify({
        name: 'editable-preview',
        type: 'module',
        dependencies: {
          react: '^18.3.1',
          'react-dom': '^18.3.1'
        },
        devDependencies: {
          '@vitejs/plugin-react': '^4.3.1',
          vite: '^5.4.2',
          tailwindcss: '^3.4.1',
          autoprefixer: '^10.4.18',
          postcss: '^8.4.35'
        },
        scripts: {
          dev: 'vite --port 3000 --host'
        }
      }, null, 2)
    }
  },
  'vite.config.js': {
    file: {
      contents: `import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    host: true
  }
})
`
    }
  },
  'tailwind.config.js': {
    file: {
      contents: `/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,jsx}",
  ],
  theme: {
    extend: {},
  },
  plugins: [],
}
`
    }
  },
  'postcss.config.js': {
    file: {
      contents: `export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
`
    }
  },
  'index.html': {
    file: {
      contents: `<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Preview</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
  </body>
</html>
`
    }
  },
  'src': {
    directory: {
      'main.jsx': {
        file: {
          contents: `import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.jsx'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
`
        }
      },
      'App.jsx': {
        file: {
          contents: `import EditablePage from './EditablePage'

function App() {
  return <EditablePage />
}

export default App
`
        }
      },
      'index.css': {
        file: {
          contents: `@tailwind base;
@tailwind components;
@tailwind utilities;

body {
  margin: 0;
  padding: 0;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen',
    'Ubuntu', 'Cantarell', 'Fira Sans', 'Droid Sans', 'Helvetica Neue',
    sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

* {
  box-sizing: border-box;
}
`
        }
      },
      'EditablePage.jsx': {
        file: {
          contents: `export default function EditablePage() {
  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-900 text-white">
      <h1 className="text-4xl font-bold">Welcome to AI Website Builder</h1>
    </div>
  );
}
`
        }
      }
    }
  }
}

function useWebContainer(editableCode) {
  const [webContainer, setWebContainer] = useState(null)
  const [previewUrl, setPreviewUrl] = useState(null)
  const [isBooting, setIsBooting] = useState(true)

  useEffect(() => {
    let isMounted = true

    async function initWebContainer() {
      try {
        console.log('[WebContainer] Booting...')
        const container = await WebContainer.boot()
        
        if (!isMounted) return

        console.log('[WebContainer] Mounting files...')
        await container.mount(files)

        console.log('[WebContainer] Installing dependencies...')
        const installProcess = await container.spawn('npm', ['install'])
        
        const installExitCode = await installProcess.exit
        if (installExitCode !== 0) {
          console.error('[WebContainer] Installation failed')
          return
        }

        console.log('[WebContainer] Starting dev server...')
        const devProcess = await container.spawn('npm', ['run', 'dev'])

        devProcess.output.pipeTo(new WritableStream({
          write(data) {
            console.log('[WebContainer Output]', data)
          }
        }))

        container.on('server-ready', (port, url) => {
          console.log('[WebContainer] Server ready at:', url)
          if (isMounted) {
            setPreviewUrl(url)
            setIsBooting(false)
          }
        })

        if (isMounted) {
          setWebContainer(container)
        }
      } catch (error) {
        console.error('[WebContainer] Error:', error)
        setIsBooting(false)
      }
    }

    initWebContainer()

    return () => {
      isMounted = false
    }
  }, [])

  // Update EditablePage.jsx when code changes
  useEffect(() => {
    if (webContainer && editableCode) {
      console.log('[WebContainer] Updating EditablePage.jsx...')
      webContainer.fs.writeFile('/src/EditablePage.jsx', editableCode)
        .then(() => console.log('[WebContainer] File updated'))
        .catch(err => console.error('[WebContainer] Update error:', err))
    }
  }, [webContainer, editableCode])

  return { webContainer, previewUrl, isBooting }
}

export default useWebContainer

