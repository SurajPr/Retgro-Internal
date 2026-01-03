# Marketing SaaS Platform

AI-powered personalized marketing message generation platform for D2C brands. Upload customer data, analyze journeys, and generate 1:1 personalized messages across WhatsApp, RCS, Email, SMS, and Push notifications using Claude AI.

## Features

### Core Capabilities
- **Multi-Source Data Integration**: Import from Shopify, AppsFlyer, Netcore, Freshdesk, Social Media
- **Smart Customer Segmentation**: Automatic persona classification (P1-P5) and journey stage prediction
- **AI Message Generation**: Claude-powered personalized messages with A/B testing variants
- **Campaign Automation**: Automated triggers for cart abandonment, re-engagement, loyalty
- **Product Recommendations**: Vector similarity-based product suggestions
- **Analytics Dashboard**: Real-time metrics, funnel analysis, and performance tracking

### Tech Stack
- **Frontend**: Next.js 14, TypeScript, Tailwind CSS, Recharts
- **Backend**: FastAPI, Python 3.11
- **Database**: PostgreSQL with pgvector extension
- **Cache/Queue**: Redis with RQ
- **AI**: Claude Sonnet 4 API
- **Infrastructure**: Docker Compose

## Project Structure

```
/marketing-saas-platform
├── backend/                    # FastAPI backend
│   ├── app/
│   │   ├── main.py            # FastAPI application
│   │   ├── config.py          # Settings
│   │   ├── database.py        # DB connection
│   │   ├── models/            # SQLAlchemy models
│   │   ├── routers/           # API endpoints
│   │   ├── services/          # Business logic
│   │   └── ml/                # ML utilities
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                   # Next.js frontend
│   ├── app/                   # Pages and layouts
│   ├── components/            # React components
│   ├── lib/                   # API client
│   └── package.json
├── data/                      # Sample data
│   └── samples/               # CSV samples
├── docker-compose.yml         # Docker setup
└── README.md
```

## Quick Start

### Prerequisites
- Docker and Docker Compose
- Claude API key ([Get one here](https://console.anthropic.com/))
- Node.js 18+ (for local frontend development)
- Python 3.11+ (for local backend development)

### 1. Clone and Setup Environment

```bash
# Clone the repository
cd /path/to/marketing-saas-platform

# Create .env file
cp .env.example .env

# Edit .env and add your Claude API key
# CLAUDE_API_KEY=your_actual_api_key_here
```

### 2. Start with Docker Compose

```bash
# Start all services (PostgreSQL, Redis, Backend)
docker-compose up -d

# Check logs
docker-compose logs -f backend

# Wait for "Database initialized successfully" message
```

The backend API will be available at: `http://localhost:8000`

API documentation: `http://localhost:8000/docs`

### 3. Setup Frontend (Development Mode)

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will be available at: `http://localhost:3000`

### 4. Load Sample Data

```bash
# Upload sample data via the UI:
# 1. Go to http://localhost:3000/dashboard/upload
# 2. Select "Product Catalog" and upload data/samples/products_sample.csv
# 3. Select "Shopify Orders" and upload data/samples/shopify_sample.csv
# 4. Select "AppsFlyer Events" and upload data/samples/appsflyer_sample.csv
# 5. Select "Netcore Campaigns" and upload data/samples/netcore_sample.csv
```

Or use the API directly:

```bash
# Upload products
curl -X POST http://localhost:8000/api/products/upload \
  -F "file=@data/samples/products_sample.csv"

# Upload Shopify data
curl -X POST http://localhost:8000/api/upload/shopify \
  -F "file=@data/samples/shopify_sample.csv"

# Update customer journeys
curl -X POST http://localhost:8000/api/customers/batch-update-journeys?limit=100
```

## Usage Guide

### 1. Upload Customer Data

Navigate to **Dashboard → Upload Data** and import CSV files from various sources:

- **Shopify**: Order history and customer data
- **AppsFlyer**: Mobile app events
- **Netcore**: Campaign engagement history
- **Freshdesk**: Support tickets
- **Social Media**: Engagement data
- **Products**: Product catalog

### 2. Analyze Customers

The platform automatically:
- Resolves customer identities (merges by email/phone)
- Classifies personas (P1: Homemaker, P2: Professional, P3: Traditional, P4: Gifting, P5: Ayurvedic)
- Predicts journey stages (Awareness → Consideration → Purchase → Experience → Loyalty)

View customer analytics in **Dashboard → Overview**

### 3. Create Campaigns

Go to **Dashboard → Campaigns** and:
1. Click "Create Campaign"
2. Set name, type (promotional, re-engagement, etc.)
3. Optional: Target specific personas or journey stages
4. Generate messages for campaign

### 4. Generate Personalized Messages

Messages are generated using Claude AI with:
- Customer context (persona, journey stage, purchase history)
- Product recommendations
- Persona-specific tone and messaging
- 3 A/B test variants per customer

**Methods:**
- Manual: Select campaign → "Generate Messages"
- Automated: Set up 3-hour triggers in Campaign Scheduler

### 5. Review and Approve Messages

Navigate to **Dashboard → Messages**:
- Filter by status (draft, approved, sent)
- Review message variants
- Approve messages
- Export approved messages as CSV for sending via Netcore/Twilio/SendGrid

### 6. Monitor Analytics

**Dashboard → Analytics** provides:
- Overview metrics (customers, messages, revenue)
- Message generation trends
- Persona distribution
- Customer journey funnel
- Revenue by persona

## API Endpoints

### Customers
- `GET /api/customers/` - List customers with filters
- `GET /api/customers/{id}` - Get customer details
- `POST /api/customers/{id}/update-journey` - Update journey stage
- `POST /api/customers/batch-update-journeys` - Batch update

### Messages
- `POST /api/messages/generate` - Generate single message
- `POST /api/messages/generate-batch` - Generate batch messages
- `GET /api/messages/` - List messages
- `POST /api/messages/{id}/approve` - Approve message
- `GET /api/messages/export/csv` - Export to CSV

### Campaigns
- `POST /api/campaigns/` - Create campaign
- `GET /api/campaigns/` - List campaigns
- `POST /api/campaigns/{id}/schedule` - Schedule campaign
- `POST /api/campaigns/trigger-automated` - Trigger automated campaigns

### Analytics
- `GET /api/analytics/overview` - Overview stats
- `GET /api/analytics/persona-distribution` - Persona breakdown
- `GET /api/analytics/journey-funnel` - Customer journey funnel
- `GET /api/analytics/message-trends` - Message trends over time

Full API documentation: http://localhost:8000/docs

## Configuration

### Environment Variables

```bash
# Claude AI
CLAUDE_API_KEY=your_claude_api_key

# Database
DATABASE_URL=postgresql://marketing_user:marketing_pass@localhost:5432/marketing_saas

# Redis
REDIS_URL=redis://localhost:6379

# Frontend
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Persona Definitions

- **P1 - Health-Conscious Homemaker**: Family purchases, health products, warm tone
- **P2 - Wellness-Focused Professional**: Premium products, convenience, aspirational tone
- **P3 - Traditional Cooking Enthusiast**: Bulk orders, traditional products, respectful tone
- **P4 - Premium Gifting Buyer**: Seasonal, high AOV, elegant tone
- **P5 - Ayurvedic Lifestyle Adopter**: A2 ghee, therapeutic products, knowledgeable tone

### Journey Stages

1. **Awareness**: No purchases, minimal engagement
2. **Consideration**: Browse activity, cart adds
3. **Purchase**: 1 recent purchase
4. **Experience**: 1-3 purchases, trying products
5. **Loyalty**: 4+ purchases, repeat buyer

## Automated Campaigns

The platform runs automated campaigns every 3 hours for:

1. **Cart Abandonment**: Customers with cart activity >24 hours, no purchase
2. **Re-engagement**: Customers inactive >30 days
3. **Post-Purchase**: Recent buyers (7-14 days ago) for cross-sell
4. **Loyalty Rewards**: High-value customers (4+ orders)

Trigger manually: **Dashboard → Campaigns → "Trigger Automated"**

## Development

### Backend Development

```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Run locally (ensure PostgreSQL and Redis are running)
uvicorn app.main:app --reload --port 8000
```

### Frontend Development

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev

# Build for production
npm run build
npm start
```

### Database Migrations

```bash
# Connect to database
docker exec -it marketing-saas-postgres-1 psql -U marketing_user -d marketing_saas

# Run SQL commands
\dt  # List tables
\d customers  # Describe customers table
```

## Troubleshooting

### Backend not starting
```bash
# Check logs
docker-compose logs backend

# Restart services
docker-compose restart

# Rebuild backend
docker-compose up -d --build backend
```

### Database connection issues
```bash
# Check PostgreSQL is running
docker-compose ps

# Test connection
docker exec -it marketing-saas-postgres-1 psql -U marketing_user -d marketing_saas -c "SELECT 1"
```

### Frontend API errors
- Ensure `NEXT_PUBLIC_API_URL` is set correctly
- Check backend is running: `curl http://localhost:8000/health`
- Check browser console for CORS errors

## Production Deployment

### Backend (Railway/Render)
1. Push code to GitHub
2. Connect to Railway/Render
3. Set environment variables
4. Deploy from `backend/` directory
5. Use managed PostgreSQL (e.g., Supabase)

### Frontend (Vercel)
1. Push code to GitHub
2. Connect to Vercel
3. Set build directory to `frontend/`
4. Set `NEXT_PUBLIC_API_URL` to production backend URL
5. Deploy

### Environment-Specific Settings
- Enable HTTPS for production
- Update CORS allowed origins in `backend/app/main.py`
- Use production-grade PostgreSQL (connection pooling)
- Set up monitoring (Sentry, LogRocket)

## Security Notes

- Never commit `.env` file with real API keys
- Use separate Claude API keys for dev/prod
- Implement rate limiting for production
- Add authentication/authorization (not included in MVP)
- Sanitize CSV uploads to prevent injection attacks

## Performance Optimization

- **Database**: Add indexes on frequently queried columns
- **Vector Search**: Use IVFFlat index for pgvector (already configured)
- **Caching**: Redis caching for frequently accessed data
- **Message Generation**: Batch processing for large campaigns
- **Frontend**: Use Next.js ISR/SSG for static pages

## Roadmap

### Phase 2 (Weeks 3-4)
- Direct API integrations (Netcore, Twilio, SendGrid)
- Real-time message sending and tracking
- Advanced ML models (LSTM for journey prediction)
- Multi-language support

### Phase 3 (Weeks 5-8)
- Image generation for rich media messages
- Customer feedback loop (track actual CTR/conversions)
- Multi-tenant support
- White-labeling options

## Support

For issues and questions:
- Check the [API documentation](http://localhost:8000/docs)
- Review sample CSV files in `data/samples/`
- Check Docker logs: `docker-compose logs`

## License

Proprietary - All rights reserved

---

Built with ❤️ for D2C marketers
