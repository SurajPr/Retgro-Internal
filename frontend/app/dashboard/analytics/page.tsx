'use client'

import { useEffect, useState } from 'react'
import { analyticsAPI } from '@/lib/api'
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'

export default function AnalyticsPage() {
  const [overview, setOverview] = useState<any>(null)
  const [personaDistribution, setPersonaDistribution] = useState<any>(null)
  const [journeyFunnel, setJourneyFunnel] = useState<any>(null)
  const [messageTrends, setMessageTrends] = useState<any>(null)
  const [revenueByPersona, setRevenueByPersona] = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const [period, setPeriod] = useState(7)

  useEffect(() => {
    loadAnalytics()
  }, [period])

  const loadAnalytics = async () => {
    setLoading(true)
    try {
      const [
        overviewRes,
        personaRes,
        funnelRes,
        trendsRes,
        revenueRes,
      ] = await Promise.all([
        analyticsAPI.getOverview(period),
        analyticsAPI.getPersonaDistribution(),
        analyticsAPI.getJourneyFunnel(),
        analyticsAPI.getMessageTrends(period),
        analyticsAPI.getRevenueByPersona(),
      ])

      setOverview(overviewRes.data)
      setPersonaDistribution(personaRes.data)
      setJourneyFunnel(funnelRes.data)
      setMessageTrends(trendsRes.data)
      setRevenueByPersona(revenueRes.data)
    } catch (error) {
      console.error('Error loading analytics:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-600">Loading analytics...</div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Analytics</h1>
          <p className="text-gray-600 mt-1">Performance metrics and insights</p>
        </div>

        <div className="flex gap-2">
          {[7, 30, 90].map((days) => (
            <button
              key={days}
              onClick={() => setPeriod(days)}
              className={`px-4 py-2 rounded-lg font-medium transition ${
                period === days
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              }`}
            >
              {days}d
            </button>
          ))}
        </div>
      </div>

      {/* Overview Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-white p-6 rounded-lg shadow">
          <div className="text-sm text-gray-600">Total Messages</div>
          <div className="text-3xl font-bold text-gray-900 mt-1">
            {overview?.total_messages || 0}
          </div>
        </div>
        <div className="bg-white p-6 rounded-lg shadow">
          <div className="text-sm text-gray-600">Total Customers</div>
          <div className="text-3xl font-bold text-gray-900 mt-1">
            {overview?.total_customers || 0}
          </div>
        </div>
        <div className="bg-white p-6 rounded-lg shadow">
          <div className="text-sm text-gray-600">Active Campaigns</div>
          <div className="text-3xl font-bold text-gray-900 mt-1">
            {overview?.active_campaigns || 0}
          </div>
        </div>
        <div className="bg-white p-6 rounded-lg shadow">
          <div className="text-sm text-gray-600">Revenue ({period}d)</div>
          <div className="text-3xl font-bold text-gray-900 mt-1">
            ₹{overview?.total_revenue?.toFixed(0) || 0}
          </div>
        </div>
      </div>

      {/* Message Trends */}
      <div className="bg-white p-6 rounded-lg shadow">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Message Generation Trends</h2>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={messageTrends?.trends || []}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="date" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Line type="monotone" dataKey="count" stroke="#2563eb" strokeWidth={2} name="Messages Generated" />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Persona Distribution */}
      <div className="bg-white p-6 rounded-lg shadow">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Customer Distribution by Persona</h2>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={personaDistribution?.personas || []}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="persona" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Bar dataKey="count" fill="#2563eb" name="Customers" />
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* Journey Funnel */}
      <div className="bg-white p-6 rounded-lg shadow">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Customer Journey Funnel</h2>
        <div className="grid grid-cols-5 gap-4">
          {journeyFunnel?.funnel?.map((stage: any, index: number) => {
            const maxCount = Math.max(...(journeyFunnel?.funnel?.map((s: any) => s.count) || [1]))
            const percentage = (stage.count / maxCount) * 100

            return (
              <div key={stage.stage} className="text-center">
                <div className="relative h-32 flex items-end justify-center">
                  <div
                    className="w-full bg-blue-500 rounded-t-lg transition-all"
                    style={{ height: `${percentage}%` }}
                  />
                </div>
                <div className="mt-2 text-2xl font-bold text-gray-900">{stage.count}</div>
                <div className="text-sm text-gray-600">{stage.stage}</div>
              </div>
            )
          })}
        </div>
      </div>

      {/* Revenue by Persona */}
      <div className="bg-white p-6 rounded-lg shadow">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Revenue by Persona</h2>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={revenueByPersona?.personas || []}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="persona" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Bar dataKey="total_revenue" fill="#10b981" name="Total Revenue (₹)" />
            <Bar dataKey="avg_order_value" fill="#6366f1" name="Avg Order Value (₹)" />
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* Performance Table */}
      <div className="bg-white p-6 rounded-lg shadow">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Persona Performance Details</h2>
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead>
              <tr>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Persona</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Customers</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Total Revenue</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Avg Order Value</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {revenueByPersona?.personas?.map((persona: any) => (
                <tr key={persona.persona}>
                  <td className="px-4 py-3 text-sm font-medium text-gray-900">{persona.persona}</td>
                  <td className="px-4 py-3 text-sm text-gray-600">{persona.customer_count}</td>
                  <td className="px-4 py-3 text-sm text-gray-600">₹{persona.total_revenue.toFixed(2)}</td>
                  <td className="px-4 py-3 text-sm text-gray-600">₹{persona.avg_order_value.toFixed(2)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
