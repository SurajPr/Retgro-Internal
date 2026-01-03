from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import Dict, List
from datetime import datetime, timedelta

from ..database import get_db
from ..models import Customer, Message, Campaign, Order, Event

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.get("/overview")
async def get_overview_stats(
    days: int = Query(7, ge=1, le=90),
    db: Session = Depends(get_db)
) -> Dict:
    """Get overview statistics"""

    cutoff_date = datetime.utcnow() - timedelta(days=days)

    # Total customers
    total_customers = db.query(func.count(Customer.id)).scalar()

    # Total messages
    total_messages = db.query(func.count(Message.id)).filter(
        Message.created_at >= cutoff_date
    ).scalar()

    # Messages by status
    messages_by_status = db.query(
        Message.status,
        func.count(Message.id).label('count')
    ).filter(
        Message.created_at >= cutoff_date
    ).group_by(Message.status).all()

    # Active campaigns
    active_campaigns = db.query(func.count(Campaign.id)).filter(
        Campaign.status == 'active'
    ).scalar()

    # Revenue in period
    total_revenue = db.query(func.sum(Order.total_amount)).filter(
        Order.order_date >= cutoff_date
    ).scalar() or 0

    return {
        "period_days": days,
        "total_customers": total_customers,
        "total_messages": total_messages,
        "messages_by_status": {
            status: count for status, count in messages_by_status
        },
        "active_campaigns": active_campaigns,
        "total_revenue": float(total_revenue)
    }


@router.get("/persona-distribution")
async def get_persona_distribution(db: Session = Depends(get_db)) -> Dict:
    """Get customer distribution by persona"""

    distribution = db.query(
        Customer.persona,
        func.count(Customer.id).label('count'),
        func.avg(Customer.total_revenue).label('avg_revenue'),
        func.avg(Customer.total_orders).label('avg_orders')
    ).group_by(Customer.persona).all()

    return {
        "personas": [
            {
                "persona": p[0] or "Unclassified",
                "count": p[1],
                "avg_revenue": float(p[2] or 0),
                "avg_orders": float(p[3] or 0)
            }
            for p in distribution
        ]
    }


@router.get("/journey-funnel")
async def get_journey_funnel(db: Session = Depends(get_db)) -> Dict:
    """Get customer journey funnel"""

    stages = ["Awareness", "Consideration", "Purchase", "Experience", "Loyalty"]

    funnel = []
    for stage in stages:
        count = db.query(func.count(Customer.id)).filter(
            Customer.journey_stage == stage
        ).scalar()

        funnel.append({
            "stage": stage,
            "count": count
        })

    return {
        "funnel": funnel
    }


@router.get("/campaign-performance")
async def get_campaign_performance(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
) -> Dict:
    """Get performance metrics for recent campaigns"""

    campaigns = db.query(Campaign).order_by(
        Campaign.created_at.desc()
    ).limit(limit).all()

    performance = []

    for campaign in campaigns:
        # Get message stats
        total_messages = db.query(func.count(Message.id)).filter(
            Message.campaign_id == campaign.id
        ).scalar()

        sent_messages = db.query(func.count(Message.id)).filter(
            and_(
                Message.campaign_id == campaign.id,
                Message.status == 'sent'
            )
        ).scalar()

        performance.append({
            "campaign_id": str(campaign.id),
            "campaign_name": campaign.name,
            "campaign_type": campaign.campaign_type,
            "total_messages": total_messages,
            "sent_messages": sent_messages,
            "created_at": campaign.created_at.isoformat()
        })

    return {
        "campaigns": performance
    }


@router.get("/message-trends")
async def get_message_trends(
    days: int = Query(30, ge=7, le=90),
    db: Session = Depends(get_db)
) -> Dict:
    """Get message generation trends over time"""

    cutoff_date = datetime.utcnow() - timedelta(days=days)

    # Group by date
    from sqlalchemy import cast, Date

    trends = db.query(
        cast(Message.created_at, Date).label('date'),
        func.count(Message.id).label('count')
    ).filter(
        Message.created_at >= cutoff_date
    ).group_by('date').order_by('date').all()

    return {
        "period_days": days,
        "trends": [
            {
                "date": str(t[0]),
                "count": t[1]
            }
            for t in trends
        ]
    }


@router.get("/engagement-metrics")
async def get_engagement_metrics(
    days: int = Query(7, ge=1, le=90),
    db: Session = Depends(get_db)
) -> Dict:
    """Get engagement metrics from events"""

    cutoff_date = datetime.utcnow() - timedelta(days=days)

    # Event counts by type
    event_counts = db.query(
        Event.event_type,
        func.count(Event.id).label('count')
    ).filter(
        Event.timestamp >= cutoff_date
    ).group_by(Event.event_type).all()

    return {
        "period_days": days,
        "event_counts": {
            event_type: count for event_type, count in event_counts
        }
    }


@router.get("/revenue-by-persona")
async def get_revenue_by_persona(db: Session = Depends(get_db)) -> Dict:
    """Get revenue breakdown by persona"""

    revenue_stats = db.query(
        Customer.persona,
        func.sum(Customer.total_revenue).label('total_revenue'),
        func.count(Customer.id).label('customer_count'),
        func.avg(Customer.avg_order_value).label('avg_order_value')
    ).group_by(Customer.persona).all()

    return {
        "personas": [
            {
                "persona": p[0] or "Unclassified",
                "total_revenue": float(p[1] or 0),
                "customer_count": p[2],
                "avg_order_value": float(p[3] or 0)
            }
            for p in revenue_stats
        ]
    }
