import { Loader2 } from 'lucide-react'

function Loader({ size = 'default', text = 'Loading...' }) {
  const sizeClass = size === 'small' ? 'w-5 h-5' : 'w-12 h-12'

  return (
    <div className="flex flex-col items-center justify-center gap-3">
      <Loader2 className={`${sizeClass} text-purple-500 animate-spin`} />
      {size !== 'small' && (
        <p className="text-gray-400 text-sm">{text}</p>
      )}
    </div>
  )
}

export default Loader

