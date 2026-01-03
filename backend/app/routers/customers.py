from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Dict, Optional

from ..database import get_db
from ..models import Customer
from ..services import JourneyEngine

router = APIRouter(prefix="/api/customers", tags=["customers"])


@router.get("/")
async def get_customers(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, le=1000),
    persona: Optional[str] = None,
    journey_stage: Optional[str] = None,
    db: Session = Depends(get_db)
) -> Dict:
    """Get customers with optional filtering"""

    query = db.query(Customer)

    if persona:
        query = query.filter(Customer.persona == persona)

    if journey_stage:
        query = query.filter(Customer.journey_stage == journey_stage)

    total = query.count()
    customers = query.offset(skip).limit(limit).all()

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "customers": [
            {
                "id": str(c.id),
                "email": c.email,
                "name": c.name,
                "persona": c.persona,
                "journey_stage": c.journey_stage,
                "total_orders": c.total_orders,
                "total_revenue": c.total_revenue,
                "last_purchase_date": c.last_purchase_date.isoformat() if c.last_purchase_date else None
            }
            for c in customers
        ]
    }


@router.get("/{customer_id}")
async def get_customer(
    customer_id: str,
    db: Session = Depends(get_db)
) -> Dict:
    """Get customer by ID"""

    customer = db.query(Customer).filter(Customer.id == customer_id).first()

    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    return {
        "id": str(customer.id),
        "email": customer.email,
        "phone": customer.phone,
        "name": customer.name,
        "persona": customer.persona,
        "journey_stage": customer.journey_stage,
        "total_orders": customer.total_orders,
        "total_revenue": customer.total_revenue,
        "avg_order_value": customer.avg_order_value,
        "first_purchase_date": customer.first_purchase_date.isoformat() if customer.first_purchase_date else None,
        "last_purchase_date": customer.last_purchase_date.isoformat() if customer.last_purchase_date else None,
        "location": customer.location,
        "created_at": customer.created_at.isoformat()
    }


@router.post("/{customer_id}/update-journey")
async def update_customer_journey(
    customer_id: str,
    db: Session = Depends(get_db)
) -> Dict:
    """Update customer's journey stage and persona"""

    engine = JourneyEngine(db)
    result = engine.update_customer_journey(customer_id)

    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])

    return result


@router.post("/batch-update-journeys")
async def batch_update_journeys(
    limit: int = Query(100, le=1000),
    db: Session = Depends(get_db)
) -> Dict:
    """Batch update journey stages for customers"""

    engine = JourneyEngine(db)
    result = engine.batch_update_journeys(limit=limit)

    return result


@router.get("/stats/personas")
async def get_persona_stats(db: Session = Depends(get_db)) -> Dict:
    """Get customer distribution by persona"""

    from sqlalchemy import func

    stats = db.query(
        Customer.persona,
        func.count(Customer.id).label('count')
    ).group_by(Customer.persona).all()

    return {
        "personas": [
            {"persona": s[0], "count": s[1]}
            for s in stats
        ]
    }


@router.get("/stats/journey-stages")
async def get_journey_stage_stats(db: Session = Depends(get_db)) -> Dict:
    """Get customer distribution by journey stage"""

    from sqlalchemy import func

    stats = db.query(
        Customer.journey_stage,
        func.count(Customer.id).label('count')
    ).group_by(Customer.journey_stage).all()

    return {
        "journey_stages": [
            {"stage": s[0], "count": s[1]}
            for s in stats
        ]
    }
