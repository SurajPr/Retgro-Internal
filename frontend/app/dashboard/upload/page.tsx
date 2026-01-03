'use client'

import { useState } from 'react'
import { uploadAPI, productAPI } from '@/lib/api'

const DATA_SOURCES = [
  { id: 'shopify', name: 'Shopify Orders', description: 'Upload customer orders and purchase history', api: uploadAPI.shopify },
  { id: 'appsflyer', name: 'AppsFlyer Events', description: 'Upload mobile app attribution and events', api: uploadAPI.appsflyer },
  { id: 'netcore', name: 'Netcore Campaigns', description: 'Upload campaign history and engagement data', api: uploadAPI.netcore },
  { id: 'freshdesk', name: 'Freshdesk Tickets', description: 'Upload customer support tickets', api: uploadAPI.freshdesk },
  { id: 'social', name: 'Social Media', description: 'Upload social media engagement data', api: uploadAPI.social },
  { id: 'products', name: 'Product Catalog', description: 'Upload product information and metadata', api: productAPI.upload },
]

export default function UploadPage() {
  const [selectedSource, setSelectedSource] = useState('')
  const [file, setFile] = useState<File | null>(null)
  const [uploading, setUploading] = useState(false)
  const [result, setResult] = useState<any>(null)
  const [error, setError] = useState('')

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0])
      setResult(null)
      setError('')
    }
  }

  const handleUpload = async () => {
    if (!file || !selectedSource) {
      setError('Please select a data source and file')
      return
    }

    setUploading(true)
    setError('')
    setResult(null)

    try {
      const source = DATA_SOURCES.find(s => s.id === selectedSource)
      if (!source) throw new Error('Invalid data source')

      const response = await source.api(file)
      setResult(response.data)
      setFile(null)

      // Reset file input
      const fileInput = document.getElementById('file-input') as HTMLInputElement
      if (fileInput) fileInput.value = ''
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || 'Upload failed')
    } finally {
      setUploading(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Upload Data</h1>
        <p className="text-gray-600 mt-1">Import customer data from various sources</p>
      </div>

      {/* Data Source Selection */}
      <div className="bg-white shadow rounded-lg p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Select Data Source</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {DATA_SOURCES.map((source) => (
            <button
              key={source.id}
              onClick={() => setSelectedSource(source.id)}
              className={`p-4 rounded-lg border-2 text-left transition ${
                selectedSource === source.id
                  ? 'border-blue-600 bg-blue-50'
                  : 'border-gray-200 hover:border-blue-300'
              }`}
            >
              <div className="font-semibold text-gray-900">{source.name}</div>
              <div className="text-sm text-gray-600 mt-1">{source.description}</div>
            </button>
          ))}
        </div>
      </div>

      {/* File Upload */}
      <div className="bg-white shadow rounded-lg p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Upload CSV File</h2>

        <div className="space-y-4">
          <div>
            <label htmlFor="file-input" className="block text-sm font-medium text-gray-700 mb-2">
              Choose CSV file
            </label>
            <input
              id="file-input"
              type="file"
              accept=".csv"
              onChange={handleFileChange}
              className="block w-full text-sm text-gray-900 border border-gray-300 rounded-lg cursor-pointer bg-gray-50 focus:outline-none"
            />
          </div>

          {file && (
            <div className="text-sm text-gray-600">
              Selected file: <span className="font-medium">{file.name}</span> ({(file.size / 1024).toFixed(2)} KB)
            </div>
          )}

          <button
            onClick={handleUpload}
            disabled={!file || !selectedSource || uploading}
            className="px-6 py-3 bg-blue-600 text-white rounded-lg font-semibold hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition"
          >
            {uploading ? 'Uploading...' : 'Upload and Process'}
          </button>
        </div>
      </div>

      {/* Results */}
      {result && (
        <div className="bg-green-50 border border-green-200 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-green-900 mb-2">Upload Successful!</h3>
          <div className="text-sm text-green-800 space-y-1">
            {Object.entries(result).map(([key, value]) => (
              <div key={key}>
                <span className="font-medium">{key}:</span> {String(value)}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Error */}
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-red-900 mb-2">Upload Failed</h3>
          <div className="text-sm text-red-800">{error}</div>
        </div>
      )}

      {/* Instructions */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
        <h3 className="text-lg font-semibold text-blue-900 mb-2">CSV Format Guidelines</h3>
        <div className="text-sm text-blue-800 space-y-2">
          <p><strong>Required columns vary by source:</strong></p>
          <ul className="list-disc list-inside space-y-1 ml-2">
            <li><strong>Shopify:</strong> email, phone, order_date, total_amount, products, status</li>
            <li><strong>AppsFlyer:</strong> email, phone, event_type, event_name, timestamp</li>
            <li><strong>Netcore:</strong> email, phone, campaign_id, action, timestamp</li>
            <li><strong>Freshdesk:</strong> email, phone, ticket_id, subject, status, category</li>
            <li><strong>Social:</strong> email, phone, platform, engagement_type, timestamp</li>
            <li><strong>Products:</strong> name, category, sku, price, health_benefits, persona_fit</li>
          </ul>
        </div>
      </div>
    </div>
  )
}
