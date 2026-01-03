from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Dict, Optional
from pydantic import BaseModel
from datetime import datetime

from ..database import get_db
from ..models import Campaign, ABTestResult
from ..services import CampaignScheduler

router = APIRouter(prefix="/api/campaigns", tags=["campaigns"])


class CreateCampaignRequest(BaseModel):
    name: str
    campaign_type: str
    target_personas: Optional[List[str]] = None
    target_journey_stages: Optional[List[str]] = None
    is_automated: bool = False


class ScheduleCampaignRequest(BaseModel):
    send_time: str  # ISO format
    customer_ids: List[str]


@router.post("/")
async def create_campaign(
    request: CreateCampaignRequest,
    db: Session = Depends(get_db)
) -> Dict:
    """Create a new campaign"""

    import uuid

    campaign = Campaign(
        id=uuid.uuid4(),
        name=request.name,
        campaign_type=request.campaign_type,
        target_personas=request.target_personas,
        target_journey_stages=request.target_journey_stages,
        is_automated=request.is_automated,
        status="draft"
    )

    db.add(campaign)
    db.commit()
    db.refresh(campaign)

    return {
        "id": str(campaign.id),
        "name": campaign.name,
        "campaign_type": campaign.campaign_type,
        "status": campaign.status,
        "created_at": campaign.created_at.isoformat()
    }


@router.get("/")
async def get_campaigns(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, le=1000),
    status: Optional[str] = None,
    db: Session = Depends(get_db)
) -> Dict:
    """Get campaigns"""

    query = db.query(Campaign)

    if status:
        query = query.filter(Campaign.status == status)

    total = query.count()
    campaigns = query.order_by(Campaign.created_at.desc()).offset(skip).limit(limit).all()

    return {
        "total": total,
        "campaigns": [
            {
                "id": str(c.id),
                "name": c.name,
                "campaign_type": c.campaign_type,
                "status": c.status,
                "target_personas": c.target_personas,
                "target_journey_stages": c.target_journey_stages,
                "created_at": c.created_at.isoformat()
            }
            for c in campaigns
        ]
    }


@router.get("/{campaign_id}")
async def get_campaign(
    campaign_id: str,
    db: Session = Depends(get_db)
) -> Dict:
    """Get campaign by ID"""

    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()

    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    # Get message count
    from ..models import Message
    message_count = db.query(Message).filter(Message.campaign_id == campaign.id).count()

    return {
        "id": str(campaign.id),
        "name": campaign.name,
        "campaign_type": campaign.campaign_type,
        "status": campaign.status,
        "target_personas": campaign.target_personas,
        "target_journey_stages": campaign.target_journey_stages,
        "is_automated": campaign.is_automated,
        "message_count": message_count,
        "created_at": campaign.created_at.isoformat()
    }


@router.post("/{campaign_id}/schedule")
async def schedule_campaign(
    campaign_id: str,
    request: ScheduleCampaignRequest,
    db: Session = Depends(get_db)
) -> Dict:
    """Schedule campaign for specific send time"""

    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()

    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    # Parse send time
    send_time = datetime.fromisoformat(request.send_time)

    # Schedule with Redis queue
    scheduler = CampaignScheduler(db)
    result = scheduler.schedule_campaign(
        campaign_id=campaign_id,
        send_time=send_time,
        customer_ids=request.customer_ids
    )

    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])

    return result


@router.post("/trigger-automated")
async def trigger_automated_campaigns(db: Session = Depends(get_db)) -> Dict:
    """Manually trigger automated campaigns"""

    scheduler = CampaignScheduler(db)
    result = scheduler.trigger_automated_campaigns()

    return result


@router.get("/{campaign_id}/ab-results")
async def get_ab_test_results(
    campaign_id: str,
    db: Session = Depends(get_db)
) -> Dict:
    """Get A/B test results for campaign"""

    results = db.query(ABTestResult).filter(
        ABTestResult.campaign_id == campaign_id
    ).all()

    return {
        "campaign_id": campaign_id,
        "variants": [
            {
                "variant_id": r.variant_id,
                "sends": r.sends,
                "opens": r.opens,
                "clicks": r.clicks,
                "conversions": r.conversions,
                "revenue": r.revenue,
                "open_rate": r.open_rate,
                "click_rate": r.click_rate,
                "conversion_rate": r.conversion_rate,
                "is_significant": r.is_significant
            }
            for r in results
        ]
    }


@router.get("/queue/status")
async def get_queue_status(db: Session = Depends(get_db)) -> Dict:
    """Get Redis queue status"""

    scheduler = CampaignScheduler(db)
    status = scheduler.get_queue_status()

    return status
