import { useState, useEffect, useRef } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import axios from 'axios'
import { BACKEND_URL } from '../config'
import Editor from '../components/Editor'
import PreviewFrame from '../components/PreviewFrame'
import ImageGallery from '../components/ImageGallery'
import Loader from '../components/Loader'
import { ArrowLeft, Code, Eye, Image as ImageIcon, Send, MessageSquare, Globe, Plus, Download, Upload } from 'lucide-react'

const DEFAULT_CODE = `<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Website Builder</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;900&display=swap" rel="stylesheet">
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Inter', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
        }
        
        .container {
            text-align: center;
            padding: 40px;
            max-width: 800px;
        }
        
        h1 {
            font-size: 48px;
            font-weight: 900;
            margin-bottom: 20px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }
        
        p {
            font-size: 20px;
            margin-bottom: 30px;
            opacity: 0.9;
        }
        
        .cta-button {
            display: inline-block;
            padding: 15px 40px;
            background: white;
            color: #667eea;
            border-radius: 50px;
            text-decoration: none;
            font-weight: 700;
            font-size: 18px;
            transition: all 0.3s ease;
            box-shadow: 0 4px 15px rgba(0,0,0,0.2);
        }
        
        .cta-button:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(0,0,0,0.3);
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Welcome to AI Website Builder</h1>
        <p>Create stunning, professional websites with AI-powered design. Just describe your idea and watch it come to life!</p>
        <a href="#" class="cta-button">Get Started</a>
    </div>
</body>
</html>`

function Builder() {
  const location = useLocation()
  const navigate = useNavigate()
  const [prompt, setPrompt] = useState('')
  const [loading, setLoading] = useState(false)
  const [editableCode, setEditableCode] = useState(DEFAULT_CODE)
  const [activeTab, setActiveTab] = useState('preview') // 'code', 'preview', 'images', 'chat'
  const [generatedImages, setGeneratedImages] = useState([])
  const [error, setError] = useState('')
  const [chatHistory, setChatHistory] = useState([])
  const [websiteIdea, setWebsiteIdea] = useState('')
  const [persistedFormData, setPersistedFormData] = useState({}); // New state to store full form data
  const fileInputRef = useRef(null)
  const [showAddMenu, setShowAddMenu] = useState(false)
  const [imagePrompt, setImagePrompt] = useState('')
  const [showImagePrompt, setShowImagePrompt] = useState(false)

  // Preview renders via inline srcDoc (fast). We no longer depend on WebContainer for preview.

  // Handle initial website from Home page
  useEffect(() => {
    if (location.state?.generatedCode) {
      setEditableCode(location.state.generatedCode)
      setActiveTab('preview')
    }
    if (location.state?.generatedImages) {
      setGeneratedImages(location.state.generatedImages)
    }
    if (location.state?.websiteIdea) {
      setWebsiteIdea(location.state.websiteIdea)
      setChatHistory([{
        type: 'system',
        message: `Website created for: "${location.state.websiteIdea}"`
      }])
    }
    if (location.state?.fullFormData) {
      setPersistedFormData(location.state.fullFormData)
    }
  }, [])

  const handleSubmit = async (promptToUse = prompt) => {
    if (!promptToUse.trim()) return

    setLoading(true)
    setError('')
    
    // Add user message to chat
    setChatHistory(prev => [...prev, { type: 'user', message: promptToUse }])

    try {
      // Determine if this is an image generation request or full website creation
      const isImageRequest = promptToUse.toLowerCase().includes('generate image') ||
                            promptToUse.toLowerCase().includes('create image') ||
                            promptToUse.toLowerCase().includes('new image') ||
                            (promptToUse.toLowerCase().includes('image') && promptToUse.toLowerCase().includes('of'))
      const isCreateWebsite = promptToUse.toLowerCase().includes('create website') ||
                              promptToUse.toLowerCase().includes('build website') ||
                              promptToUse.toLowerCase().includes('generate website') ||
                              promptToUse.toLowerCase().includes('make a website') ||
                              promptToUse.toLowerCase().includes('landing page')

      if (isCreateWebsite) {
        // End-to-end: generate images then website code using backend helper
        const submitData = new FormData()
        // Add all persisted form fields
        Object.keys(persistedFormData).forEach(key => {
          const value = persistedFormData[key]
          if (value !== null && value !== '' && value !== undefined) {
            // Special handling for File objects: re-append them
            if (value instanceof File) {
              submitData.append(key, value)
            } else {
              submitData.append(key, String(value))
            }
          }
        })
        // Add the new idea (promptToUse) which might be an updated prompt
        submitData.append('idea', promptToUse)

        const response = await axios.post(`${BACKEND_URL}/create_website`, submitData, {
          headers: {
            // Let axios/browser handle Content-Type for FormData
          },
          maxContentLength: Infinity,
          maxBodyLength: Infinity
        })

        if (response.data.success) {
          const newImages = (response.data.images || []).map(img => `${BACKEND_URL}${img}`)
          console.log('[Builder] 🖼️ Generated images:', newImages)
          if (newImages.length) setGeneratedImages(prev => [...prev, ...newImages])
          if (response.data.code) setEditableCode(response.data.code)
          setActiveTab('preview')
          setChatHistory(prev => [...prev, { 
            type: 'assistant', 
            message: 'Professional website created. Preview updated and images available.' 
          }])
        } else {
          setError(response.data.error || 'Failed to create website')
          setChatHistory(prev => [...prev, { 
            type: 'error', 
            message: response.data.error || 'Failed to create website' 
          }])
        }
      } else if (isImageRequest) {
        // Generate images
        const response = await axios.post(`${BACKEND_URL}/generate_image`, {
          prompt: promptToUse
        })

        if (response.data.success) {
          const newImages = response.data.images.map(img => `${BACKEND_URL}${img}`)
          setGeneratedImages(prev => [...prev, ...newImages])
          setActiveTab('images')
          setChatHistory(prev => [...prev, { 
            type: 'assistant', 
            message: `Generated ${newImages.length} images. Check the Images tab!` 
          }])
        } else {
          setError(response.data.error || 'Failed to generate images')
          setChatHistory(prev => [...prev, { 
            type: 'error', 
            message: response.data.error || 'Failed to generate images' 
          }])
        }
      } else {
        // Edit website - pass available images to AI
        const availableImages = generatedImages.map(img => {
          // Convert full URL back to path format for AI
          return img.replace(BACKEND_URL, '')
        })
        
        const response = await axios.post(`${BACKEND_URL}/edit_component`, {
          prompt: promptToUse,
          currentCode: editableCode,
          availableImages: availableImages
        })

        if (response.data.success) {
          setEditableCode(response.data.code)
          setActiveTab('preview')
          setChatHistory(prev => [...prev, { 
            type: 'assistant', 
            message: 'Website updated! Check the Preview tab.' 
          }])
        } else {
          setError(response.data.error || 'Failed to update website')
          setChatHistory(prev => [...prev, { 
            type: 'error', 
            message: response.data.error || 'Failed to update website' 
          }])
        }
      }
      
      setPrompt('')
    } catch (err) {
      console.error('Error:', err)
      const errorMsg = err.response?.data?.error || err.message || 'An error occurred'
      setError(errorMsg)
      setChatHistory(prev => [...prev, { type: 'error', message: errorMsg }])
    } finally {
      setLoading(false)
    }
  }

  const handleFileUpload = async (event) => {
    const file = event.target.files[0]
    if (!file) return

    // Convert to base64 and add to images
    const reader = new FileReader()
    reader.onload = (e) => {
      setGeneratedImages(prev => [...prev, e.target.result])
      setChatHistory(prev => [...prev, { 
        type: 'assistant', 
        message: 'Image uploaded successfully!' 
      }])
      setActiveTab('images')
    }
    reader.readAsDataURL(file)
  }

  const handleDownload = async () => {
    try {
      // Extract image filenames from the HTML
      const imageRegex = /\/static\/generated\/([^"']+\.(png|jpg|jpeg|gif|webp))/gi
      const matches = [...editableCode.matchAll(imageRegex)]
      const imageFilenames = [...new Set(matches.map(m => m[1]))]

      // Create a zip file with JSZip
      const JSZip = (await import('jszip')).default
      const zip = new JSZip()

      // Add the HTML file
      zip.file('index.html', editableCode)

      // Download each image and add to zip
      if (imageFilenames.length > 0) {
        const imagesFolder = zip.folder('static/generated')
        
        for (const filename of imageFilenames) {
          try {
            const response = await fetch(`${BACKEND_URL}/static/generated/${filename}`)
            if (response.ok) {
              const blob = await response.blob()
              imagesFolder.file(filename, blob)
            }
          } catch (err) {
            console.error(`Failed to download image: ${filename}`, err)
          }
        }
      }

      // Generate and download the zip
      const content = await zip.generateAsync({ type: 'blob' })
      const url = URL.createObjectURL(content)
      const link = document.createElement('a')
      link.href = url
      link.download = `website-${Date.now()}.zip`
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      URL.revokeObjectURL(url)

      setChatHistory(prev => [...prev, { 
        type: 'assistant', 
        message: 'Website downloaded successfully! Extract the zip file and open index.html in your browser.' 
      }])
    } catch (err) {
      console.error('Download error:', err)
      setError('Failed to download website')
    }
  }

  const handlePublishToWordPress = async () => {
    if (!editableCode) {
      setError('No website content to publish')
      return
    }

    setLoading(true)
    setError('')

    try {
      // Extract title from HTML
      let title = 'AI Generated Website'
      const titleMatch = editableCode.match(/<title[^>]*>([^<]+)<\/title>/i)
      if (titleMatch) {
        title = titleMatch[1].trim()
      } else {
        // Try to get first h1
        const h1Match = editableCode.match(/<h1[^>]*>([^<]+)<\/h1>/i)
        if (h1Match) {
          title = h1Match[1].trim()
        }
      }

      // Extract all images from HTML - both img tags and CSS background images
      const imageRegex = /<img[^>]+src=["']([^"']+)["'][^>]*>/gi
      const imageMatches = [...editableCode.matchAll(imageRegex)]
      const imageUrls = [...new Set(imageMatches.map(m => m[1]))]
      
      // Also extract images from CSS (background-image: url(...))
      const cssImageRegex = /url\(["']?([^"')]+)["']?\)/gi
      const cssMatches = [...editableCode.matchAll(cssImageRegex)]
      const cssImageUrls = [...new Set(cssMatches.map(m => m[1]))]
      
      // Also check for images in data attributes, srcset, etc.
      const srcsetRegex = /srcset=["']([^"']+)["']/gi
      const srcsetMatches = [...editableCode.matchAll(srcsetRegex)]
      const srcsetUrls = []
      srcsetMatches.forEach(match => {
        // srcset can have multiple URLs: "image1.jpg 1x, image2.jpg 2x"
        const urls = match[1].split(',').map(url => url.trim().split(' ')[0])
        srcsetUrls.push(...urls)
      })
      
      // Combine all image URLs
      const allImageUrls = [...new Set([...imageUrls, ...cssImageUrls, ...srcsetUrls])]
      
      console.log('[Builder] Found images:', {
        imgTags: imageUrls.length,
        cssImages: cssImageUrls.length,
        srcsetImages: srcsetUrls.length,
        total: allImageUrls.length,
        allUrls: allImageUrls
      })
      
      // Filter out data URIs and external URLs, keep only local/backend images
      const imagesToUpload = allImageUrls
        .filter(url => {
          // Skip data URIs
          if (url.startsWith('data:')) {
            console.log('[Builder] Skipping data URI:', url.substring(0, 50))
            return false
          }
          // Include any backend URLs (even if they're full URLs)
          if (url.startsWith('http://') || url.startsWith('https://')) {
            // Include if it's our backend URL or localhost
            const isBackend = url.includes(BACKEND_URL) || url.includes('127.0.0.1') || url.includes('localhost')
            if (isBackend) {
              console.log('[Builder] Including backend URL:', url)
            } else {
              console.log('[Builder] Skipping external URL:', url)
            }
            return isBackend
          }
          // Include local/static images (any variation)
          if (url.startsWith('/static/') || url.startsWith('../static/') || url.includes('/static/')) {
            console.log('[Builder] Including static image:', url)
            return true
          }
          // Include relative paths that look like images
          if (url.match(/\.(png|jpg|jpeg|gif|webp|svg)(\?|$)/i)) {
            console.log('[Builder] Including image file:', url)
            return true
          }
          console.log('[Builder] Skipping:', url)
          return false
        })
        .map(url => {
          // Convert to absolute URL if relative
          let absoluteUrl = url
          if (url.startsWith('/static/')) {
            absoluteUrl = `${BACKEND_URL}${url}`
          } else if (url.startsWith('../static/')) {
            absoluteUrl = `${BACKEND_URL}${url.replace('../', '/')}`
          } else if (url.includes('/static/') && !url.startsWith('http')) {
            absoluteUrl = `${BACKEND_URL}${url.startsWith('/') ? url : '/' + url}`
          } else if (!url.startsWith('http')) {
            absoluteUrl = `${BACKEND_URL}${url.startsWith('/') ? url : '/' + url}`
          }
          
          // Extract filename
          let filename = url.split('/').pop() || `image-${Date.now()}.jpg`
          // Remove query parameters if any
          filename = filename.split('?')[0]
          // If no extension, try to infer from URL or add default
          if (!filename.match(/\.(png|jpg|jpeg|gif|webp|svg)$/i)) {
            filename = `${filename}.jpg`
          }
          
          return {
            url: absoluteUrl,
            filename: filename
          }
        })

      console.log('[Builder] Publishing to WordPress:', { title, imagesCount: imagesToUpload.length })

      // Call backend API
      const response = await axios.post(`${BACKEND_URL}/publish-to-wordpress`, {
        title,
        htmlContent: editableCode,
        images: imagesToUpload
      })

      if (response.data.success) {
        const postUrl = response.data.postUrl
        setChatHistory(prev => [...prev, { 
          type: 'assistant', 
          message: `Website published successfully to WordPress! Redirecting...` 
        }])
        
        // Redirect to WordPress post
        window.open(postUrl, '_blank')
      } else {
        setError(response.data.error || 'Failed to publish to WordPress')
        setChatHistory(prev => [...prev, { 
          type: 'error', 
          message: response.data.error || 'Failed to publish to WordPress' 
        }])
      }
    } catch (err) {
      console.error('Publish error:', err)
      const errorMsg = err.response?.data?.error || err.message || 'Failed to publish to WordPress'
      setError(errorMsg)
      setChatHistory(prev => [...prev, { type: 'error', message: errorMsg }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="h-screen flex flex-col bg-gray-900">
      {/* Header */}
      <header className="bg-gray-800 border-b border-gray-700 px-6 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <button
              onClick={() => navigate('/')}
              className="text-gray-400 hover:text-white transition-colors"
            >
              <ArrowLeft className="w-6 h-6" />
            </button>
            <div className="flex items-center gap-2">
              <Globe className="w-6 h-6 text-purple-400" />
              <h1 className="text-xl font-bold text-white">AI Website Maker</h1>
            </div>
          </div>

          {/* Tab Selector */}
          <div className="flex gap-2">
            <button
              onClick={() => setActiveTab('preview')}
              className={`px-4 py-2 rounded-lg flex items-center gap-2 transition-colors ${
                activeTab === 'preview'
                  ? 'bg-purple-600 text-white'
                  : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
              }`}
            >
              <Eye className="w-4 h-4" />
              Preview
            </button>
            <button
              onClick={() => setActiveTab('code')}
              className={`px-4 py-2 rounded-lg flex items-center gap-2 transition-colors ${
                activeTab === 'code'
                  ? 'bg-purple-600 text-white'
                  : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
              }`}
            >
              <Code className="w-4 h-4" />
              Code
            </button>
            <button
              onClick={() => setActiveTab('chat')}
              className={`px-4 py-2 rounded-lg flex items-center gap-2 transition-colors ${
                activeTab === 'chat'
                  ? 'bg-purple-600 text-white'
                  : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
              }`}
            >
              <MessageSquare className="w-4 h-4" />
              Chat {chatHistory.length > 0 && `(${chatHistory.length})`}
            </button>
            <button
              onClick={() => setActiveTab('images')}
              className={`px-4 py-2 rounded-lg flex items-center gap-2 transition-colors ${
                activeTab === 'images'
                  ? 'bg-purple-600 text-white'
                  : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
              }`}
            >
              <ImageIcon className="w-4 h-4" />
              Images {generatedImages.length > 0 && `(${generatedImages.length})`}
            </button>
          </div>
        </div>
      </header>

      {/* Chat Input */}
      <div className="bg-gray-800 border-b border-gray-700 px-6 py-4">
        <div className="flex gap-3 items-center">
          <input
            type="file"
            ref={fileInputRef}
            onChange={handleFileUpload}
            accept="image/*"
            className="hidden"
          />
          
          <div className="relative">
            <button
              onClick={() => setShowAddMenu(v => !v)}
              className="bg-gray-700 hover:bg-gray-600 text-white w-10 h-10 rounded-lg flex items-center justify-center transition-colors flex-shrink-0"
              title="Add: Upload or Create Image"
            >
              <Plus className="w-5 h-5" />
            </button>
            {showAddMenu && (
              <div className="absolute z-20 mt-2 w-48 rounded-lg border border-gray-700 bg-gray-800 shadow-xl">
                <button
                  onClick={() => { setShowAddMenu(false); fileInputRef.current?.click() }}
                  className="w-full text-left px-3 py-2 text-sm text-gray-200 hover:bg-gray-700 rounded-t-lg"
                >
                  Upload image…
                </button>
                <button
                  onClick={() => { setShowAddMenu(false); setShowImagePrompt(true) }}
                  className="w-full text-left px-3 py-2 text-sm text-gray-200 hover:bg-gray-700 rounded-b-lg"
                >
                  Create image with AI…
                </button>
              </div>
            )}
          </div>
          <button
            onClick={handleDownload}
            className="bg-green-600 hover:bg-green-700 text-white w-10 h-10 rounded-lg flex items-center justify-center transition-colors flex-shrink-0"
            title="Download Website (HTML + Images)"
          >
            <Download className="w-5 h-5" />
          </button>
          <button
            onClick={handlePublishToWordPress}
            disabled={loading || !editableCode}
            className="bg-green-600 hover:bg-green-700 disabled:bg-gray-700 disabled:cursor-not-allowed text-white px-4 py-2 rounded-lg flex items-center gap-2 transition-colors flex-shrink-0"
            title="Publish to WordPress"
          >
            {loading ? (
              <Loader size="small" />
            ) : (
              <Upload className="w-4 h-4" />
            )}
            <span className="hidden sm:inline">Host to WordPress</span>
          </button>
          
          <input
            type="text"
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault()
                handleSubmit()
              }
            }}
            placeholder="Tell AI what to change or type 'create image of …'"
            className="flex-1 bg-gray-900 text-white px-4 py-3 rounded-lg border border-gray-700 focus:border-purple-500 focus:ring-2 focus:ring-purple-500 outline-none"
            disabled={loading}
          />
          
          <button
            onClick={() => handleSubmit()}
            disabled={loading || !prompt.trim()}
            className="bg-purple-600 hover:bg-purple-700 disabled:bg-gray-700 disabled:cursor-not-allowed text-white px-6 py-3 rounded-lg flex items-center gap-2 transition-colors"
          >
            {loading ? (
              <>
                <Loader size="small" />
                Processing...
              </>
            ) : (
              <>
                <Send className="w-4 h-4" />
                Send
              </>
            )}
          </button>
        </div>
        {error && (
          <div className="mt-3 bg-red-900 bg-opacity-50 border border-red-500 text-red-200 px-4 py-2 rounded-lg">
            {error}
          </div>
        )}
      </div>

      {/* Main Content Area */}
      <div className="flex-1 overflow-hidden">
        {activeTab === 'preview' && (
          <div className="h-full p-4 md:p-6 lg:p-8 bg-gray-950">
            <div className="h-full rounded-xl border border-gray-800 overflow-hidden bg-transparent">
              <PreviewFrame editableCode={editableCode} />
            </div>
          </div>
        )}
        {activeTab === 'code' && (
          <Editor code={editableCode} onChange={setEditableCode} />
        )}
        {activeTab === 'chat' && (
          <div className="h-full bg-gray-900 overflow-auto p-6">
            <div className="max-w-4xl mx-auto space-y-4">
              {chatHistory.length === 0 ? (
                <div className="text-center text-gray-400 mt-20">
                  <MessageSquare className="w-16 h-16 mx-auto mb-4 opacity-50" />
                  <p className="text-lg">Start chatting to modify your website</p>
                  <p className="text-sm mt-2">Ask AI to add features, change styles, or generate images</p>
                </div>
              ) : (
                chatHistory.map((msg, idx) => (
                  <div
                    key={idx}
                    className={`p-4 rounded-lg ${
                      msg.type === 'user'
                        ? 'bg-purple-900 bg-opacity-50 ml-12'
                        : msg.type === 'assistant'
                        ? 'bg-gray-800 mr-12'
                        : msg.type === 'system'
                        ? 'bg-blue-900 bg-opacity-50 text-center'
                        : 'bg-red-900 bg-opacity-50 mr-12'
                    }`}
                  >
                    <p className="text-white">{msg.message}</p>
                  </div>
                ))
              )}
            </div>
          </div>
        )}
        {activeTab === 'images' && (
          <ImageGallery images={generatedImages} />
        )}
      </div>
      {showImagePrompt && (
        <div className="fixed inset-0 z-30 flex items-center justify-center bg-black/60">
          <div className="w-full max-w-md rounded-xl border border-gray-700 bg-gray-800 p-5">
            <h3 className="text-white text-lg font-semibold mb-3">Create image with AI</h3>
            <input
              type="text"
              value={imagePrompt}
              onChange={e => setImagePrompt(e.target.value)}
              placeholder="Describe the image you want"
              className="w-full bg-gray-900 text-white px-3 py-2 rounded-lg border border-gray-700 focus:border-purple-500 focus:ring-2 focus:ring-purple-500 outline-none"
            />
            <div className="mt-4 flex justify-end gap-2">
              <button
                onClick={() => { setShowImagePrompt(false); setImagePrompt('') }}
                className="px-4 py-2 rounded-lg bg-gray-700 text-white hover:bg-gray-600"
              >
                Cancel
              </button>
              <button
                onClick={async () => {
                  if (!imagePrompt.trim()) return
                  setShowImagePrompt(false)
                  setPrompt('')
                  await handleSubmit('create image ' + imagePrompt)
                  setImagePrompt('')
                }}
                className="px-4 py-2 rounded-lg bg-purple-600 text-white hover:bg-purple-700"
              >
                Create
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default Builder
