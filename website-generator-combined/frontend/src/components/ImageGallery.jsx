import { Download } from 'lucide-react'

function ImageGallery({ images }) {
  const handleDownload = async (imageUrl, index) => {
    try {
      const response = await fetch(imageUrl)
      const blob = await response.blob()
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `generated-image-${index + 1}.png`
      document.body.appendChild(a)
      a.click()
      document.body.removeChild(a)
      window.URL.revokeObjectURL(url)
    } catch (error) {
      console.error('Download failed:', error)
    }
  }

  if (images.length === 0) {
    return (
      <div className="h-full flex items-center justify-center bg-gray-900 text-gray-400">
        <div className="text-center">
          <p className="text-lg mb-2">No images generated yet</p>
          <p className="text-sm">
            Ask for an image in your prompt (e.g., "Generate an image of a sunset")
          </p>
        </div>
      </div>
    )
  }

  return (
    <div className="h-full overflow-auto bg-gray-900 p-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 max-w-6xl mx-auto">
        {images.map((imageUrl, index) => (
          <div
            key={index}
            className="relative group rounded-lg overflow-hidden bg-gray-800 border border-gray-700 hover:border-purple-500 transition-all"
          >
            <img
              src={imageUrl}
              alt={`Generated ${index + 1}`}
              className="w-full h-auto object-cover"
              onLoad={() => {
                console.log('[ImageGallery] ✅ Image loaded:', imageUrl)
              }}
              onError={(e) => {
                console.error('[ImageGallery] ❌ Failed to load:', imageUrl)
                e.target.src = 'data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" width="400" height="300"><rect fill="%23333" width="400" height="300"/><text fill="%23fff" x="50%" y="50%" text-anchor="middle" dy=".3em">Image Load Error</text></svg>'
              }}
            />
            <div className="absolute inset-0 bg-black bg-opacity-0 group-hover:bg-opacity-50 transition-all flex items-center justify-center">
              <button
                onClick={() => handleDownload(imageUrl, index)}
                className="opacity-0 group-hover:opacity-100 transition-opacity bg-purple-600 hover:bg-purple-700 text-white px-4 py-2 rounded-lg flex items-center gap-2"
              >
                <Download className="w-4 h-4" />
                Download
              </button>
            </div>
            <div className="absolute bottom-2 right-2 bg-gray-900 bg-opacity-80 text-white px-3 py-1 rounded-full text-sm">
              Image {index + 1}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

export default ImageGallery

