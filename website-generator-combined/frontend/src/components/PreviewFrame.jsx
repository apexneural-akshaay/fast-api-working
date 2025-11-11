import { useEffect, useMemo, useState } from 'react'
import { BACKEND_URL } from '../config'
import Loader from './Loader'

function sanitizeHTMLForPreview(htmlCode) {
  if (!htmlCode) return ''
  
  // The HTML should already have correct paths from the backend
  // Just ensure any relative paths are converted to absolute
  let sanitized = htmlCode
  
  try {
    // Fix relative image paths to full URLs
    sanitized = sanitized.replace(
      /src=["'](?!http)([^"']+)["']/g,
      (match, path) => {
        console.log('[PreviewFrame] Found image path:', path)
        
        // Handle ../backend/static/generated/ paths
        if (path.startsWith('../backend/static/')) {
          const converted = `src="${BACKEND_URL}/${path.replace('../backend/', '')}"`
          console.log('[PreviewFrame] Converted ../backend/ path to:', converted)
          return converted
        }
        // Handle web project/backend/static/generated/ paths
        if (path.startsWith('web project/backend/static/')) {
          const converted = `src="${BACKEND_URL}/${path.replace('web project/backend/', '')}"`
          console.log('[PreviewFrame] Converted web project/ path to:', converted)
          return converted
        }
        // Handle backend/static/generated/ paths
        if (path.startsWith('backend/static/')) {
          const converted = `src="${BACKEND_URL}/${path.replace('backend/', '')}"`
          console.log('[PreviewFrame] Converted backend/ path to:', converted)
          return converted
        }
        // Handle /static/ paths (CORRECT FORMAT)
        if (path.startsWith('/static/')) {
          const converted = `src="${BACKEND_URL}${path}"`
          console.log('[PreviewFrame] Converted /static/ path to:', converted)
          return converted
        }
        // Handle static/ paths (e.g., from generated code)
        if (path.startsWith('static/')) {
          const converted = `src="${BACKEND_URL}/${path}"`
          console.log('[PreviewFrame] Converted static/ path to:', converted)
          return converted
        }
        // Handle /generated/ paths (e.g., from backend where /static/ is implicitly handled)
        if (path.startsWith('/generated/')) {
          const converted = `src="${BACKEND_URL}/static${path}"`
          console.log('[PreviewFrame] Converted /generated/ path to:', converted)
          return converted
        }
        console.log('[PreviewFrame] Path not matched, keeping original:', match)
        return match
      }
    )
    
    // Fix background-image and any CSS url(...) URLs (robust to spaces/quotes)
    sanitized = sanitized.replace(
      /url\(\s*['"]?\s*(?!https?:)([^'"\)]+?)\s*['"]?\s*\)/g,
      (match, rawPath) => {
        const path = rawPath.trim()
        console.log('[PreviewFrame] Found CSS url path:', path)
        // Normalize known path prefixes
        if (path.startsWith('../backend/static/')) {
          const converted = `url("${BACKEND_URL}/${path.replace('../backend/', '')}")`
          console.log('[PreviewFrame] Converted ../backend/ path to:', converted)
          return converted
        }
        if (path.startsWith('web project/backend/static/')) {
          const converted = `url("${BACKEND_URL}/${path.replace('web project/backend/', '')}")`
          console.log('[PreviewFrame] Converted web project/ path to:', converted)
          return converted
        }
        if (path.startsWith('backend/static/')) {
          const converted = `url("${BACKEND_URL}/${path.replace('backend/', '')}")`
          console.log('[PreviewFrame] Converted backend/ path to:', converted)
          return converted
        }
        if (path.startsWith('/static/')) {
          const converted = `url("${BACKEND_URL}${path}")`
          console.log('[PreviewFrame] Converted /static/ path to:', converted)
          return converted
        }
        if (path.startsWith('static/')) {
          const converted = `url("${BACKEND_URL}/${path}")`
          console.log('[PreviewFrame] Converted static/ path to:', converted)
          return converted
        }
        // Handle /generated/ paths in CSS urls
        if (path.startsWith('/generated/')) {
          const converted = `url("${BACKEND_URL}/static${path}")`
          console.log('[PreviewFrame] Converted /generated/ CSS url to:', converted)
          return converted
        }
        console.log('[PreviewFrame] CSS url not matched, keeping:', match)
        return match
      }
    )
  } catch (error) {
    console.error('Error sanitizing HTML:', error)
  }
  
  return sanitized
}

function PreviewFrame({ url, editableCode }) {
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(false)

  const srcDoc = useMemo(() => {
    if (!editableCode) return ''
    
    console.log('[PreviewFrame] Original editableCode:', editableCode.substring(0, 500)); // Log first 500 chars
    
    // Sanitize the HTML code to fix image paths
    let sanitizedHTML = sanitizeHTMLForPreview(editableCode)
    
    // Inject script to prevent navigation, handle anchor links, and scroll to top
    const navigationScript = `
    <script>
      // Scroll to top on load to prevent content cutoff
      (function() {
        window.addEventListener('load', function() {
          window.scrollTo(0, 0);
          document.documentElement.scrollTop = 0;
          document.body.scrollTop = 0;
        });
        // Also try on DOMContentLoaded for faster execution
        if (document.readyState === 'loading') {
          document.addEventListener('DOMContentLoaded', function() {
            window.scrollTo(0, 0);
            document.documentElement.scrollTop = 0;
            document.body.scrollTop = 0;
          });
        } else {
          // Already loaded, scroll immediately
          window.scrollTo(0, 0);
          document.documentElement.scrollTop = 0;
          document.body.scrollTop = 0;
        }
      })();
      
      // Prevent all navigation except anchor links
      document.addEventListener('click', function(e) {
        const target = e.target.closest('a');
        if (target && target.href) {
          const href = target.getAttribute('href');
          
          // Allow anchor links (stay on page)
          if (href && href.startsWith('#')) {
            e.preventDefault();
            const element = document.querySelector(href);
            if (element) {
              element.scrollIntoView({ behavior: 'smooth' });
            }
            return;
          }
          
          // Allow external links (open in new tab)
          if (href && (href.startsWith('http://') || href.startsWith('https://'))) {
            e.preventDefault();
            window.open(href, '_blank');
            return;
          }
          
          // Block all other navigation (relative paths)
          e.preventDefault();
          console.log('Navigation blocked:', href);
        }
      }, true);
      
      // Handle form submissions to prevent navigation
      document.addEventListener('submit', function(e) {
        e.preventDefault();
        const form = e.target;
        if (form.id === 'contact-form' || form.closest('#contact')) {
          // Show success message if form has message element
          const messageEl = document.getElementById('form-message');
          if (messageEl) {
            messageEl.classList.remove('hidden');
            messageEl.className = 'mt-4 text-center p-4 bg-green-100 text-green-700 rounded-lg';
            messageEl.textContent = 'Thank you for your message! We will get back to you soon.';
            form.reset();
            setTimeout(() => {
              messageEl.classList.add('hidden');
            }, 5000);
          }
        }
      }, true);
    </script>
    `;
    
    // Inject the script before closing body tag
    sanitizedHTML = sanitizedHTML.replace('</body>', navigationScript + '</body>');
    
    return sanitizedHTML
  }, [editableCode])

  useEffect(() => {
    setLoading(true)
    setError(false)
  }, [url, srcDoc])

  const handleLoad = () => {
    setLoading(false)
  }

  const handleError = () => {
    setLoading(false)
    setError(true)
  }

  // Always use inline srcDoc so CSS and images work consistently inside our styled container
  const iframeProps = { srcDoc }

  return (
    <div className="relative h-full w-full bg-gray-950">
      <div className="absolute inset-0 pointer-events-none" style={{boxShadow:'inset 0 0 0 1px rgba(148,163,184,0.12)'}} />
      {loading && (
        <div className="absolute inset-0 flex items-center justify-center bg-gray-900">
          <Loader />
        </div>
      )}
      {error && (
        <div className="absolute inset-0 flex items-center justify-center bg-gray-900 text-red-400">
          <div className="text-center">
            <p className="text-lg font-semibold mb-2">Failed to load preview</p>
            <p className="text-sm">Check console for errors</p>
          </div>
        </div>
      )}
      <iframe
        title="Preview"
        className="w-full h-full border-0"
        onLoad={handleLoad}
        onError={handleError}
        sandbox="allow-scripts allow-same-origin allow-forms allow-popups allow-popups-to-escape-sandbox allow-modals"
        allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
        {...iframeProps}
      />
    </div>
  )
}

export default PreviewFrame
