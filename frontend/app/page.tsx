import Link from 'next/link'

export default function Home() {
  return (
    <div className="min-h-screen flex flex-col items-center justify-center p-8 bg-gradient-to-b from-blue-50 to-white">
      <div className="max-w-4xl text-center space-y-8">
        <h1 className="text-6xl font-bold text-gray-900">
          Marketing SaaS Platform
        </h1>

        <p className="text-2xl text-gray-600">
          AI-powered personalized marketing messages for D2C brands
        </p>

        <div className="space-y-4">
          <p className="text-lg text-gray-700">
            Upload customer data, analyze journeys, and generate personalized messages
            across WhatsApp, RCS, Email, SMS, and Push notifications.
          </p>
        </div>

        <div className="flex gap-4 justify-center mt-8">
          <Link
            href="/dashboard"
            className="px-8 py-3 bg-blue-600 text-white rounded-lg font-semibold hover:bg-blue-700 transition"
          >
            Go to Dashboard
          </Link>

          <Link
            href="/dashboard/upload"
            className="px-8 py-3 bg-white border-2 border-blue-600 text-blue-600 rounded-lg font-semibold hover:bg-blue-50 transition"
          >
            Upload Data
          </Link>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-12">
          <div className="p-6 bg-white rounded-lg shadow-md">
            <h3 className="text-xl font-semibold mb-2">Smart Segmentation</h3>
            <p className="text-gray-600">
              Automatic persona classification and journey stage prediction
            </p>
          </div>

          <div className="p-6 bg-white rounded-lg shadow-md">
            <h3 className="text-xl font-semibold mb-2">AI Messages</h3>
            <p className="text-gray-600">
              Claude-powered personalized message generation with A/B testing
            </p>
          </div>

          <div className="p-6 bg-white rounded-lg shadow-md">
            <h3 className="text-xl font-semibold mb-2">Automation</h3>
            <p className="text-gray-600">
              Automated campaigns for cart abandonment, re-engagement, and more
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}
