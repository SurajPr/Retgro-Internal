'use client'

import { useEffect, useState } from 'react'
import { campaignAPI, messageAPI, customerAPI } from '@/lib/api'

export default function CampaignsPage() {
  const [campaigns, setCampaigns] = useState<any[]>([])
  const [loading, setLoading] = useState(true)
  const [showCreateModal, setShowCreateModal] = useState(false)
  const [showGenerateModal, setShowGenerateModal] = useState(false)
  const [selectedCampaign, setSelectedCampaign] = useState<any>(null)

  // Form states
  const [campaignName, setCampaignName] = useState('')
  const [campaignType, setCampaignType] = useState('promotional')
  const [targetPersonas, setTargetPersonas] = useState<string[]>([])
  const [targetStages, setTargetStages] = useState<string[]>([])

  useEffect(() => {
    loadCampaigns()
  }, [])

  const loadCampaigns = async () => {
    try {
      const response = await campaignAPI.getAll()
      setCampaigns(response.data.campaigns)
    } catch (error) {
      console.error('Error loading campaigns:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleCreateCampaign = async () => {
    try {
      await campaignAPI.create({
        name: campaignName,
        campaign_type: campaignType,
        target_personas: targetPersonas.length > 0 ? targetPersonas : undefined,
        target_journey_stages: targetStages.length > 0 ? targetStages : undefined,
      })

      setShowCreateModal(false)
      loadCampaigns()

      // Reset form
      setCampaignName('')
      setCampaignType('promotional')
      setTargetPersonas([])
      setTargetStages([])
    } catch (error) {
      console.error('Error creating campaign:', error)
    }
  }

  const handleTriggerAutomated = async () => {
    try {
      await campaignAPI.triggerAutomated()
      alert('Automated campaigns triggered successfully!')
      loadCampaigns()
    } catch (error) {
      console.error('Error triggering campaigns:', error)
    }
  }

  const handleGenerateMessages = async (campaignId: string) => {
    try {
      // Get customers matching campaign criteria
      const campaign = campaigns.find(c => c.id === campaignId)

      if (campaign) {
        const params: any = {}
        if (campaign.target_personas && campaign.target_personas.length > 0) {
          params.persona = campaign.target_personas[0]
        }

        const response = await customerAPI.getAll(params)
        const customerIds = response.data.customers.slice(0, 10).map((c: any) => c.id)

        if (customerIds.length > 0) {
          await messageAPI.generateBatch({
            customer_ids: customerIds,
            campaign_id: campaignId,
          })

          alert(`Generating messages for ${customerIds.length} customers...`)
        }
      }
    } catch (error) {
      console.error('Error generating messages:', error)
    }
  }

  const personas = ['P1', 'P2', 'P3', 'P4', 'P5']
  const stages = ['Awareness', 'Consideration', 'Purchase', 'Experience', 'Loyalty']

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-600">Loading campaigns...</div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Campaigns</h1>
          <p className="text-gray-600 mt-1">Manage marketing campaigns and automation</p>
        </div>

        <div className="flex gap-2">
          <button
            onClick={handleTriggerAutomated}
            className="px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition"
          >
            Trigger Automated
          </button>
          <button
            onClick={() => setShowCreateModal(true)}
            className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition"
          >
            Create Campaign
          </button>
        </div>
      </div>

      {/* Campaigns List */}
      <div className="grid grid-cols-1 gap-4">
        {campaigns.map((campaign) => (
          <div key={campaign.id} className="bg-white shadow rounded-lg p-6">
            <div className="flex justify-between items-start">
              <div className="flex-1">
                <h3 className="text-lg font-semibold text-gray-900">{campaign.name}</h3>

                <div className="flex items-center gap-2 mt-2">
                  <span className={`px-2 py-1 text-xs rounded-full ${
                    campaign.status === 'active' ? 'bg-green-100 text-green-800' :
                    campaign.status === 'draft' ? 'bg-gray-100 text-gray-800' :
                    'bg-blue-100 text-blue-800'
                  }`}>
                    {campaign.status}
                  </span>
                  <span className="text-sm text-gray-600">{campaign.campaign_type}</span>
                </div>

                <div className="mt-3 text-sm text-gray-600 space-y-1">
                  {campaign.target_personas && campaign.target_personas.length > 0 && (
                    <div>Target Personas: {campaign.target_personas.join(', ')}</div>
                  )}
                  {campaign.target_journey_stages && campaign.target_journey_stages.length > 0 && (
                    <div>Target Stages: {campaign.target_journey_stages.join(', ')}</div>
                  )}
                  <div>Created: {new Date(campaign.created_at).toLocaleDateString()}</div>
                </div>
              </div>

              <div className="flex gap-2">
                <button
                  onClick={() => handleGenerateMessages(campaign.id)}
                  className="px-3 py-1 text-sm bg-blue-600 text-white rounded hover:bg-blue-700 transition"
                >
                  Generate Messages
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>

      {campaigns.length === 0 && (
        <div className="text-center py-12 bg-white rounded-lg shadow">
          <p className="text-gray-600">No campaigns found</p>
          <button
            onClick={() => setShowCreateModal(true)}
            className="mt-4 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition"
          >
            Create Your First Campaign
          </button>
        </div>
      )}

      {/* Create Campaign Modal */}
      {showCreateModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-lg max-w-lg w-full p-6">
            <div className="flex justify-between items-start mb-4">
              <h2 className="text-xl font-bold">Create Campaign</h2>
              <button
                onClick={() => setShowCreateModal(false)}
                className="text-gray-500 hover:text-gray-700"
              >
                ✕
              </button>
            </div>

            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Campaign Name
                </label>
                <input
                  type="text"
                  value={campaignName}
                  onChange={(e) => setCampaignName(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="e.g., Summer Sale 2024"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Campaign Type
                </label>
                <select
                  value={campaignType}
                  onChange={(e) => setCampaignType(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="promotional">Promotional</option>
                  <option value="transactional">Transactional</option>
                  <option value="re_engagement">Re-engagement</option>
                  <option value="cart_abandonment">Cart Abandonment</option>
                  <option value="loyalty">Loyalty</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Target Personas (Optional)
                </label>
                <div className="flex gap-2 flex-wrap">
                  {personas.map((persona) => (
                    <button
                      key={persona}
                      onClick={() => {
                        setTargetPersonas(prev =>
                          prev.includes(persona)
                            ? prev.filter(p => p !== persona)
                            : [...prev, persona]
                        )
                      }}
                      className={`px-3 py-1 text-sm rounded-lg transition ${
                        targetPersonas.includes(persona)
                          ? 'bg-blue-600 text-white'
                          : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                      }`}
                    >
                      {persona}
                    </button>
                  ))}
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Target Journey Stages (Optional)
                </label>
                <div className="flex gap-2 flex-wrap">
                  {stages.map((stage) => (
                    <button
                      key={stage}
                      onClick={() => {
                        setTargetStages(prev =>
                          prev.includes(stage)
                            ? prev.filter(s => s !== stage)
                            : [...prev, stage]
                        )
                      }}
                      className={`px-3 py-1 text-sm rounded-lg transition ${
                        targetStages.includes(stage)
                          ? 'bg-blue-600 text-white'
                          : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                      }`}
                    >
                      {stage}
                    </button>
                  ))}
                </div>
              </div>

              <div className="pt-4 border-t flex gap-2">
                <button
                  onClick={() => setShowCreateModal(false)}
                  className="flex-1 px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 transition"
                >
                  Cancel
                </button>
                <button
                  onClick={handleCreateCampaign}
                  disabled={!campaignName}
                  className="flex-1 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition"
                >
                  Create Campaign
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
