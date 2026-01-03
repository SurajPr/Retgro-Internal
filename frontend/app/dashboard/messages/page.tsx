'use client'

import { useEffect, useState } from 'react'
import { messageAPI, customerAPI, campaignAPI } from '@/lib/api'

export default function MessagesPage() {
  const [messages, setMessages] = useState<any[]>([])
  const [loading, setLoading] = useState(true)
  const [selectedMessage, setSelectedMessage] = useState<any>(null)
  const [filter, setFilter] = useState('all')

  useEffect(() => {
    loadMessages()
  }, [filter])

  const loadMessages = async () => {
    try {
      const params = filter !== 'all' ? { status: filter } : {}
      const response = await messageAPI.getAll(params)
      setMessages(response.data.messages)
    } catch (error) {
      console.error('Error loading messages:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleApprove = async (messageId: string, variantLabel: string) => {
    try {
      await messageAPI.approve(messageId, variantLabel)
      loadMessages()
      setSelectedMessage(null)
    } catch (error) {
      console.error('Error approving message:', error)
    }
  }

  const handleExport = async () => {
    try {
      const response = await messageAPI.exportCSV({ status: 'approved' })
      const csv = convertToCSV(response.data.data)
      downloadCSV(csv, 'approved_messages.csv')
    } catch (error) {
      console.error('Error exporting messages:', error)
    }
  }

  const convertToCSV = (data: any[]) => {
    if (data.length === 0) return ''

    const headers = Object.keys(data[0]).join(',')
    const rows = data.map(row => Object.values(row).map(v => `"${v}"`).join(','))

    return [headers, ...rows].join('\n')
  }

  const downloadCSV = (csv: string, filename: string) => {
    const blob = new Blob([csv], { type: 'text/csv' })
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = filename
    a.click()
    window.URL.revokeObjectURL(url)
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-600">Loading messages...</div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Messages</h1>
          <p className="text-gray-600 mt-1">Review and approve generated messages</p>
        </div>

        <button
          onClick={handleExport}
          className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition"
        >
          Export Approved (CSV)
        </button>
      </div>

      {/* Filters */}
      <div className="bg-white shadow rounded-lg p-4">
        <div className="flex gap-2">
          {['all', 'draft', 'approved', 'sent'].map((status) => (
            <button
              key={status}
              onClick={() => setFilter(status)}
              className={`px-4 py-2 rounded-lg font-medium transition ${
                filter === status
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              }`}
            >
              {status.charAt(0).toUpperCase() + status.slice(1)}
            </button>
          ))}
        </div>
      </div>

      {/* Messages List */}
      <div className="grid grid-cols-1 gap-4">
        {messages.map((message) => (
          <div key={message.id} className="bg-white shadow rounded-lg p-6">
            <div className="flex justify-between items-start">
              <div className="flex-1">
                <div className="flex items-center gap-2 mb-2">
                  <span className={`px-2 py-1 text-xs rounded-full ${
                    message.status === 'approved' ? 'bg-green-100 text-green-800' :
                    message.status === 'sent' ? 'bg-blue-100 text-blue-800' :
                    'bg-gray-100 text-gray-800'
                  }`}>
                    {message.status}
                  </span>
                  <span className="text-sm text-gray-500">{message.channel}</span>
                  <span className="text-sm text-gray-500">Variant {message.variant_id}</span>
                </div>

                <p className="text-gray-900 mb-2">{message.message_text}</p>

                <div className="text-sm text-gray-500">
                  Customer: {message.customer_id.substring(0, 8)}...
                </div>
              </div>

              <div className="flex gap-2">
                <button
                  onClick={() => setSelectedMessage(message)}
                  className="px-3 py-1 text-sm bg-gray-100 text-gray-700 rounded hover:bg-gray-200 transition"
                >
                  View Details
                </button>

                {message.status === 'draft' && (
                  <button
                    onClick={() => handleApprove(message.id, message.variant_id)}
                    className="px-3 py-1 text-sm bg-blue-600 text-white rounded hover:bg-blue-700 transition"
                  >
                    Approve
                  </button>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>

      {messages.length === 0 && (
        <div className="text-center py-12 bg-white rounded-lg shadow">
          <p className="text-gray-600">No messages found</p>
        </div>
      )}

      {/* Message Details Modal */}
      {selectedMessage && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-lg max-w-2xl w-full max-h-screen overflow-y-auto p-6">
            <div className="flex justify-between items-start mb-4">
              <h2 className="text-xl font-bold">Message Details</h2>
              <button
                onClick={() => setSelectedMessage(null)}
                className="text-gray-500 hover:text-gray-700"
              >
                ✕
              </button>
            </div>

            <div className="space-y-4">
              <div>
                <h3 className="font-semibold mb-2">Current Message:</h3>
                <div className="p-3 bg-gray-50 rounded">{selectedMessage.message_text}</div>
              </div>

              <div>
                <h3 className="font-semibold mb-2">Status:</h3>
                <span className="px-2 py-1 text-sm rounded-full bg-gray-100">{selectedMessage.status}</span>
              </div>

              <div>
                <h3 className="font-semibold mb-2">Channel:</h3>
                <span className="text-gray-700">{selectedMessage.channel}</span>
              </div>

              {selectedMessage.recommended_products && (
                <div>
                  <h3 className="font-semibold mb-2">Recommended Products:</h3>
                  <div className="text-sm text-gray-600">
                    {selectedMessage.recommended_products.join(', ')}
                  </div>
                </div>
              )}

              {selectedMessage.status === 'draft' && (
                <div className="pt-4 border-t">
                  <button
                    onClick={() => handleApprove(selectedMessage.id, selectedMessage.variant_id)}
                    className="w-full px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition"
                  >
                    Approve Message
                  </button>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
