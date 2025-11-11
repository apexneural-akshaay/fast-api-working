import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Wand2, Globe } from 'lucide-react'
import axios from 'axios'
import { BACKEND_URL } from '../config'
import Loader from '../components/Loader'

// Business categories and subcategories
const BUSINESS_CATEGORIES = {
  'Technology': ['Software Development', 'IT Services', 'Web Development', 'Mobile Apps', 'Cloud Services', 'Cybersecurity', 'AI/ML', 'Data Analytics'],
  'Retail': ['E-commerce', 'Fashion & Apparel', 'Electronics', 'Home & Garden', 'Beauty & Cosmetics', 'Sports & Outdoors', 'Books & Media', 'Toys & Games'],
  'Food & Beverage': ['Restaurant', 'Coffee Shop', 'Bakery', 'Cafe', 'Bar & Pub', 'Food Delivery', 'Catering', 'Fast Food'],
  'Healthcare': ['Hospital', 'Clinic', 'Pharmacy', 'Dental', 'Mental Health', 'Fitness & Wellness', 'Medical Equipment', 'Telemedicine'],
  'Education': ['School', 'University', 'Online Courses', 'Tutoring', 'Training & Workshops', 'Educational Technology', 'Language Learning', 'Professional Development'],
  'Finance': ['Banking', 'Investment', 'Insurance', 'Accounting', 'Financial Planning', 'Cryptocurrency', 'Real Estate', 'Tax Services'],
  'Professional Services': ['Legal Services', 'Consulting', 'Marketing & Advertising', 'HR Services', 'Business Services', 'Architecture', 'Engineering', 'Design'],
  'Hospitality & Tourism': ['Hotel', 'Travel Agency', 'Tour Operator', 'Event Planning', 'Restaurant & Catering', 'Spa & Wellness', 'Adventure Tourism', 'Luxury Services'],
  'Manufacturing': ['Industrial Manufacturing', 'Textiles', 'Automotive', 'Electronics Manufacturing', 'Food Processing', 'Packaging', 'Machinery', 'Chemicals'],
  'Transportation': ['Logistics', 'Shipping', 'Courier Services', 'Taxi Services', 'Car Rental', 'Freight', 'Warehousing', 'Supply Chain'],
  'Real Estate': ['Property Management', 'Real Estate Agency', 'Property Development', 'Construction', 'Interior Design', 'Home Services', 'Property Investment', 'Architecture'],
  'Entertainment': ['Media Production', 'Music & Audio', 'Gaming', 'Sports & Recreation', 'Theater & Arts', 'Events & Entertainment', 'Photography', 'Video Production'],
  'Other': ['Non-profit', 'Charity', 'Government', 'Agriculture', 'Energy', 'Utilities', 'Telecommunications', 'Other']
}

// Popular Google Fonts for website
const FONT_OPTIONS = [
  'Inter',
  'Roboto',
  'Open Sans',
  'Lato',
  'Poppins',
  'Montserrat',
  'Raleway',
  'Playfair Display',
  'Merriweather',
  'Source Sans Pro',
  'Nunito',
  'Oswald',
  'Ubuntu',
  'Crimson Text',
  'Lora'
]

function Home() {
  const [formData, setFormData] = useState({
    siteName: '',
    businessSize: 'Small',
    businessCategory: '',
    businessSubCategory: '',
    themeColor: '#4f46e5',
    fontName: 'Inter',
    logoImage: null,
    faviconImage: null,
    aboutBusiness: '',
    businessAddress: '',
    email: '',
    phone: '',
    facebook: '',
    instagram: '',
    linkedin: '',
    twitter: '',
    services: '',
    extraPrompt: ''
  })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const navigate = useNavigate()
  
  // Get subcategories based on selected category
  const availableSubCategories = formData.businessCategory 
    ? BUSINESS_CATEGORIES[formData.businessCategory] || []
    : []

  const handleInputChange = (e) => {
    const { name, value } = e.target
    setFormData(prev => {
      const newData = {
        ...prev,
        [name]: value
      }
      // If category changes, reset subcategory
      if (name === 'businessCategory') {
        newData.businessSubCategory = ''
      }
      return newData
    })
    setError('')
  }

  const handleFileChange = (e, fieldName) => {
    const file = e.target.files[0]
    if (file) {
      setFormData(prev => ({
        ...prev,
        [fieldName]: file
      }))
    }
  }

  const handleCreateWebsite = async () => {
    // Validate required fields
    if (!formData.siteName.trim()) {
      setError('Site name is required')
      return
    }
    if (!formData.businessCategory.trim()) {
      setError('Business Category is required')
      return
    }
    if (!formData.businessSubCategory.trim()) {
      setError('Business Sub Category is required')
      return
    }

    setLoading(true)
    setError('')

    try {
      console.log('Creating website from form data:', formData)
      
      // Create FormData for file uploads
      const submitData = new FormData()
      
      // Add all form fields
      Object.keys(formData).forEach(key => {
        const value = formData[key]
        if (value !== null && value !== '' && value !== undefined) {
          if (key === 'logoImage' || key === 'faviconImage') {
            // Only append if it's a File object
            if (value instanceof File) {
              submitData.append(key, value)
              console.log(`[DEBUG] Added file: ${key}`, value.name)
            }
          } else {
            // Append all other fields as strings
            submitData.append(key, String(value))
            console.log(`[DEBUG] Added field: ${key} = ${value}`)
          }
        }
      })
      
      // Debug: Log FormData contents
      console.log('[DEBUG] FormData entries:')
      for (const [key, value] of submitData.entries()) {
        console.log(`  ${key}:`, value instanceof File ? `File(${value.name})` : value)
      }
      
      // Call the create_website endpoint
      // Axios will automatically set Content-Type with boundary for FormData
      const response = await axios.post(`${BACKEND_URL}/create_website`, submitData, {
        headers: {
          // Don't set Content-Type - let axios/browser handle it
        },
        maxContentLength: Infinity,
        maxBodyLength: Infinity
      })

      if (response.data.success) {
        const generatedCode = response.data.code
        console.log('[SUCCESS] Website generated successfully!')
        console.log('[SUCCESS] Code length:', generatedCode?.length || 0)
        console.log('[SUCCESS] Code starts with:', generatedCode?.substring(0, 100) || 'N/A')
        console.log('[SUCCESS] Images count:', response.data.images?.length || 0)
        
        // Validate code before navigating
        if (!generatedCode || generatedCode.trim().length < 100) {
          console.error('[ERROR] Generated code is too short or empty')
          setError('Generated website code is invalid. Please try again.')
          return
        }
        
        if (!generatedCode.trim().startsWith('<!DOCTYPE') && !generatedCode.trim().startsWith('<html')) {
          console.error('[ERROR] Generated code does not have proper HTML structure')
          console.error('[ERROR] Code preview:', generatedCode.substring(0, 200))
          setError('Generated website code is not valid HTML. Please try again.')
          return
        }
        
        // Navigate to builder with the generated code and images
        navigate('/builder', { 
          state: { 
            generatedCode: generatedCode,
            generatedImages: response.data.images ? response.data.images.map(img => {
              // Ensure image URLs are complete
              if (img.startsWith('http')) {
                return img
              } else if (img.startsWith('/')) {
                return `${BACKEND_URL}${img}`
              } else {
                return `${BACKEND_URL}/static/generated/${img}`
              }
            }) : [],
            websiteIdea: `${formData.siteName} - ${formData.businessCategory}`,
            fullFormData: formData // Pass the entire formData object
          } 
        })
      } else {
        setError(response.data.error || response.data.message || 'Failed to create website')
      }
    } catch (err) {
      console.error('[ERROR] Error creating website:', err)
      console.error('[ERROR] Response:', err.response?.data)
      console.error('[ERROR] Status:', err.response?.status)

      let errorMessage = 'An unexpected error occurred.';

      if (err.code === 'ERR_NETWORK') {
        errorMessage = 'Network Error: Could not connect to the server. Please ensure the backend server is running and accessible (e.g., no firewall issues or incorrect URL).';
      } else if (err.response) {
        // Server responded with a status other than 2xx
        errorMessage = err.response.data?.error || err.response.data?.message || `Server responded with status ${err.response.status}`;
        if (err.response.status === 415) {
          errorMessage = `Content type error: ${errorMessage}. Please check browser console for details.`;
        }
      } else if (err.request) {
        // Request was made but no response was received
        errorMessage = 'No response from server. It might be down or unreachable.';
      } else {
        // Something happened in setting up the request that triggered an Error
        errorMessage = err.message;
      }
      
      setError(errorMessage)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-purple-900 to-gray-900">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="flex justify-center items-center gap-3 mb-4">
            <Globe className="w-12 h-12 text-purple-400" />
            <h1 className="text-4xl md:text-5xl font-bold text-white">
              AI Website Builder
            </h1>
          </div>
          <p className="text-lg md:text-xl text-gray-300 max-w-4xl mx-auto">
            Fill the fields below (and optionally add an AI prompt). We will generate content, hero image, and finalize your site.
          </p>
        </div>

        {/* Form Section */}
        <div className="max-w-6xl mx-auto">
          <div className="bg-gray-800 bg-opacity-70 backdrop-blur-lg rounded-2xl p-6 md:p-10 border border-purple-500 shadow-2xl">
            {/* Top Section - Two Columns */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
              {/* Row 1: Site name (left) | Business size (right) */}
              <div>
                <label className="block text-white font-medium mb-2">Site name</label>
                <input
                  type="text"
                  name="siteName"
                  value={formData.siteName}
                  onChange={handleInputChange}
                  placeholder="My Business"
                  className="w-full bg-gray-900 text-white rounded-lg px-4 py-3 border border-gray-700 focus:border-purple-500 focus:ring-2 focus:ring-purple-500 outline-none"
                  disabled={loading}
                />
              </div>

              <div>
                <label className="block text-white font-medium mb-2">Business size</label>
                <select
                  name="businessSize"
                  value={formData.businessSize}
                  onChange={handleInputChange}
                  className="w-full bg-gray-900 text-white rounded-lg px-4 py-3 border border-gray-700 focus:border-purple-500 focus:ring-2 focus:ring-purple-500 outline-none"
                  disabled={loading}
                >
                  <option value="Small">Small</option>
                  <option value="Medium">Medium</option>
                  <option value="Large">Large</option>
                  <option value="Enterprise">Enterprise</option>
                </select>
              </div>

              {/* Row 2: Category (left) | Sub Category (right) */}
              <div>
                <label className="block text-white font-medium mb-2">Business Category</label>
                <select
                  name="businessCategory"
                  value={formData.businessCategory}
                  onChange={handleInputChange}
                  className="w-full bg-gray-900 text-white rounded-lg px-4 py-3 border border-gray-700 focus:border-purple-500 focus:ring-2 focus:ring-purple-500 outline-none"
                  disabled={loading}
                >
                  <option value="">Select Category</option>
                  {Object.keys(BUSINESS_CATEGORIES).map(category => (
                    <option key={category} value={category}>{category}</option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-white font-medium mb-2">Sub Category</label>
                <select
                  name="businessSubCategory"
                  value={formData.businessSubCategory}
                  onChange={handleInputChange}
                  className="w-full bg-gray-900 text-white rounded-lg px-4 py-3 border border-gray-700 focus:border-purple-500 focus:ring-2 focus:ring-purple-500 outline-none disabled:opacity-50 disabled:cursor-not-allowed"
                  disabled={loading || !formData.businessCategory}
                >
                  <option value="">Select Sub Category</option>
                  {availableSubCategories.map(subCategory => (
                    <option key={subCategory} value={subCategory}>{subCategory}</option>
                  ))}
                </select>
              </div>

              {/* Row 3: Theme color (left) | Font name (right) */}
              <div>
                <label className="block text-white font-medium mb-2">Theme color</label>
                <div className="flex gap-2">
                  <input
                    type="color"
                    name="themeColor"
                    value={formData.themeColor}
                    onChange={handleInputChange}
                    className="w-16 h-12 rounded-lg border border-gray-700 cursor-pointer bg-gray-900"
                    disabled={loading}
                  />
                  <input
                    type="text"
                    name="themeColor"
                    value={formData.themeColor}
                    onChange={handleInputChange}
                    className="flex-1 bg-gray-900 text-white rounded-lg px-4 py-3 border border-gray-700 focus:border-purple-500 focus:ring-2 focus:ring-purple-500 outline-none"
                    disabled={loading}
                  />
                </div>
              </div>

              <div>
                <label className="block text-white font-medium mb-2">Font name</label>
                <select
                  name="fontName"
                  value={formData.fontName}
                  onChange={handleInputChange}
                  className="w-full bg-gray-900 text-white rounded-lg px-4 py-3 border border-gray-700 focus:border-purple-500 focus:ring-2 focus:ring-purple-500 outline-none"
                  disabled={loading}
                >
                  {FONT_OPTIONS.map(font => (
                    <option key={font} value={font}>{font}</option>
                  ))}
                </select>
              </div>

              {/* Row 4: Logo image (left) | Favicon image (right) */}
              <div>
                <label className="block text-white font-medium mb-2">Logo image</label>
                <input
                  type="file"
                  accept="image/*"
                  onChange={(e) => handleFileChange(e, 'logoImage')}
                  className="w-full bg-gray-900 text-white rounded-lg px-4 py-3 border border-gray-700 focus:border-purple-500 focus:ring-2 focus:ring-purple-500 outline-none file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-semibold file:bg-purple-600 file:text-white hover:file:bg-purple-700"
                  disabled={loading}
                />
              </div>

              <div>
                <label className="block text-white font-medium mb-2">Favicon image</label>
                <input
                  type="file"
                  accept="image/*"
                  onChange={(e) => handleFileChange(e, 'faviconImage')}
                  className="w-full bg-gray-900 text-white rounded-lg px-4 py-3 border border-gray-700 focus:border-purple-500 focus:ring-2 focus:ring-purple-500 outline-none file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-semibold file:bg-purple-600 file:text-white hover:file:bg-purple-700"
                  disabled={loading}
                />
              </div>
            </div>

            {/* Middle Section - Full Width: About your business */}
            <div className="mb-6">
              <label className="block text-white font-medium mb-2">About your business</label>
              <textarea
                name="aboutBusiness"
                value={formData.aboutBusiness || ''}
                onChange={handleInputChange}
                rows="4"
                placeholder="What do you do?"
                className="w-full bg-gray-900 text-white rounded-lg px-4 py-3 border border-gray-700 focus:border-purple-500 focus:ring-2 focus:ring-purple-500 outline-none resize-y"
                disabled={loading}
              />
            </div>

            {/* Contact Information - Two Columns */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
              {/* Row 1: Business address (left) | Email (right) */}
              <div>
                <label className="block text-white font-medium mb-2">Business address</label>
                <input
                  type="text"
                  name="businessAddress"
                  value={formData.businessAddress}
                  onChange={handleInputChange}
                  placeholder="123 Main St, City, State ZIP"
                  className="w-full bg-gray-900 text-white rounded-lg px-4 py-3 border border-gray-700 focus:border-purple-500 focus:ring-2 focus:ring-purple-500 outline-none"
                  disabled={loading}
                />
              </div>

              <div>
                <label className="block text-white font-medium mb-2">Email</label>
                <input
                  type="email"
                  name="email"
                  value={formData.email}
                  onChange={handleInputChange}
                  placeholder="contact@business.com"
                  className="w-full bg-gray-900 text-white rounded-lg px-4 py-3 border border-gray-700 focus:border-purple-500 focus:ring-2 focus:ring-purple-500 outline-none"
                  disabled={loading}
                />
              </div>

              {/* Row 2: Phone (full width) */}
              <div className="md:col-span-2">
                <label className="block text-white font-medium mb-2">Phone</label>
                <input
                  type="tel"
                  name="phone"
                  value={formData.phone}
                  onChange={handleInputChange}
                  placeholder="+1 (555) 123-4567"
                  className="w-full bg-gray-900 text-white rounded-lg px-4 py-3 border border-gray-700 focus:border-purple-500 focus:ring-2 focus:ring-purple-500 outline-none"
                  disabled={loading}
                />
              </div>

              {/* Row 3: Facebook (left) | Instagram (right) */}
              <div>
                <label className="block text-white font-medium mb-2">Facebook</label>
                <input
                  type="url"
                  name="facebook"
                  value={formData.facebook}
                  onChange={handleInputChange}
                  placeholder="https://facebook.com/..."
                  className="w-full bg-gray-900 text-white rounded-lg px-4 py-3 border border-gray-700 focus:border-purple-500 focus:ring-2 focus:ring-purple-500 outline-none"
                  disabled={loading}
                />
              </div>

              <div>
                <label className="block text-white font-medium mb-2">Instagram</label>
                <input
                  type="url"
                  name="instagram"
                  value={formData.instagram}
                  onChange={handleInputChange}
                  placeholder="https://instagram.com/..."
                  className="w-full bg-gray-900 text-white rounded-lg px-4 py-3 border border-gray-700 focus:border-purple-500 focus:ring-2 focus:ring-purple-500 outline-none"
                  disabled={loading}
                />
              </div>

              {/* Row 4: LinkedIn (left) | Twitter (right) */}
              <div>
                <label className="block text-white font-medium mb-2">LinkedIn</label>
                <input
                  type="url"
                  name="linkedin"
                  value={formData.linkedin}
                  onChange={handleInputChange}
                  placeholder="https://linkedin.com/..."
                  className="w-full bg-gray-900 text-white rounded-lg px-4 py-3 border border-gray-700 focus:border-purple-500 focus:ring-2 focus:ring-purple-500 outline-none"
                  disabled={loading}
                />
              </div>

              <div>
                <label className="block text-white font-medium mb-2">Twitter</label>
                <input
                  type="url"
                  name="twitter"
                  value={formData.twitter}
                  onChange={handleInputChange}
                  placeholder="https://twitter.com/..."
                  className="w-full bg-gray-900 text-white rounded-lg px-4 py-3 border border-gray-700 focus:border-purple-500 focus:ring-2 focus:ring-purple-500 outline-none"
                  disabled={loading}
                />
              </div>
            </div>

            {/* Bottom Section - Full Width Text Areas */}
            <div className="space-y-6 mb-6">
              <div>
                <label className="block text-white font-medium mb-2">List of services</label>
                <textarea
                  name="services"
                  value={formData.services}
                  onChange={handleInputChange}
                  rows="4"
                  placeholder="One per line. Example:&#10;Website Development - Fast, secure sites&#10;Cloud Migration - Lift-and-shift or re-platform&#10;Automation - Save time with custom workflows"
                  className="w-full bg-gray-900 text-white rounded-lg px-4 py-3 border border-gray-700 focus:border-purple-500 focus:ring-2 focus:ring-purple-500 outline-none resize-y"
                  disabled={loading}
                />
              </div>

              <div>
                <label className="block text-white font-medium mb-2">Optional: extra AI prompt</label>
                <textarea
                  name="extraPrompt"
                  value={formData.extraPrompt}
                  onChange={handleInputChange}
                  rows="3"
                  placeholder="Tone, style, special requests..."
                  className="w-full bg-gray-900 text-white rounded-lg px-4 py-3 border border-gray-700 focus:border-purple-500 focus:ring-2 focus:ring-purple-500 outline-none resize-y"
                  disabled={loading}
                />
              </div>
            </div>
            
            {error && (
              <div className="mb-6 bg-red-900 bg-opacity-50 border border-red-500 text-red-200 px-4 py-3 rounded-lg">
                {error}
              </div>
            )}
            
            <button
              onClick={handleCreateWebsite}
              disabled={loading || !formData.siteName.trim() || !formData.businessCategory.trim() || !formData.businessSubCategory.trim()}
              className="w-full bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700 disabled:from-gray-600 disabled:to-gray-700 disabled:cursor-not-allowed text-white font-bold py-5 px-8 rounded-lg transition-all duration-200 transform hover:scale-105 disabled:transform-none flex items-center justify-center gap-3 text-xl shadow-lg"
            >
              {loading ? (
                <>
                  <Loader size="small" />
                  Creating Your Professional Website...
                </>
              ) : (
                <>
                  <Wand2 className="w-6 h-6" />
                  Build My Website
                </>
              )}
            </button>
            <p className="text-gray-400 text-sm text-center mt-4">
              After submit, you'll be redirected to Home with your new content.
            </p>
          </div>
        </div>

        {/* Footer */}
        <div className="text-center mt-8 text-gray-400">
          <p className="text-sm">Powered by Claude AI & Google Gemini</p>
        </div>
      </div>
    </div>
  )
}

export default Home
