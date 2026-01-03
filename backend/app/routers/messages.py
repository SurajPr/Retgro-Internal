from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Dict, Optional
from pydantic import BaseModel

from ..database import get_db
from ..models import Message, MessageVariant
from ..services import MessageGenerator

router = APIRouter(prefix="/api/messages", tags=["messages"])


class GenerateMessageRequest(BaseModel):
    customer_id: str
    campaign_id: Optional[str] = None
    channel: str = "whatsapp"
    campaign_goal: str = "engagement"


class BatchGenerateRequest(BaseModel):
    customer_ids: List[str]
    campaign_id: str
    channel: str = "whatsapp"


class ApproveMessageRequest(BaseModel):
    variant_label: str  # A, B, or C


@router.post("/generate")
async def generate_message(
    request: GenerateMessageRequest,
    db: Session = Depends(get_db)
) -> Dict:
    """Generate personalized message for a customer"""

    generator = MessageGenerator(db)
    result = await generator.generate_message(
        customer_id=request.customer_id,
        campaign_id=request.campaign_id,
        channel=request.channel,
        campaign_goal=request.campaign_goal
    )

    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])

    return result


@router.post("/generate-batch")
async def generate_batch_messages(
    request: BatchGenerateRequest,
    db: Session = Depends(get_db)
) -> Dict:
    """Generate messages for multiple customers"""

    generator = MessageGenerator(db)
    result = await generator.generate_batch_messages(
        customer_ids=request.customer_ids,
        campaign_id=request.campaign_id,
        channel=request.channel
    )

    return result


@router.get("/")
async def get_messages(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, le=1000),
    status: Optional[str] = None,
    campaign_id: Optional[str] = None,
    db: Session = Depends(get_db)
) -> Dict:
    """Get messages with optional filtering"""

    query = db.query(Message)

    if status:
        query = query.filter(Message.status == status)

    if campaign_id:
        query = query.filter(Message.campaign_id == campaign_id)

    total = query.count()
    messages = query.order_by(Message.created_at.desc()).offset(skip).limit(limit).all()

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "messages": [
            {
                "id": str(m.id),
                "customer_id": str(m.customer_id),
                "campaign_id": str(m.campaign_id) if m.campaign_id else None,
                "message_text": m.message_text,
                "variant_id": m.variant_id,
                "channel": m.channel,
                "status": m.status,
                "recommended_products": m.recommended_products,
                "created_at": m.created_at.isoformat()
            }
            for m in messages
        ]
    }


@router.get("/{message_id}")
async def get_message(
    message_id: str,
    db: Session = Depends(get_db)
) -> Dict:
    """Get message by ID with all variants"""

    message = db.query(Message).filter(Message.id == message_id).first()

    if not message:
        raise HTTPException(status_code=404, detail="Message not found")

    variants = db.query(MessageVariant).filter(MessageVariant.message_id == message.id).all()

    return {
        "id": str(message.id),
        "customer_id": str(message.customer_id),
        "message_text": message.message_text,
        "variant_id": message.variant_id,
        "channel": message.channel,
        "status": message.status,
        "variants": [
            {
                "variant_label": v.variant_label,
                "message_text": v.message_text,
                "is_selected": v.is_selected
            }
            for v in variants
        ],
        "recommended_products": message.recommended_products,
        "metadata": message.metadata,
        "created_at": message.created_at.isoformat()
    }


@router.post("/{message_id}/approve")
async def approve_message(
    message_id: str,
    request: ApproveMessageRequest,
    db: Session = Depends(get_db)
) -> Dict:
    """Approve a message and select variant"""

    message = db.query(Message).filter(Message.id == message_id).first()

    if not message:
        raise HTTPException(status_code=404, detail="Message not found")

    # Update message status
    message.status = "approved"

    # Update selected variant
    variants = db.query(MessageVariant).filter(MessageVariant.message_id == message.id).all()

    for variant in variants:
        if variant.variant_label == request.variant_label:
            variant.is_selected = True
            message.message_text = variant.message_text
            message.variant_id = variant.variant_label
        else:
            variant.is_selected = False

    db.commit()

    return {
        "id": str(message.id),
        "status": "approved",
        "selected_variant": request.variant_label
    }


@router.post("/bulk-approve")
async def bulk_approve_messages(
    message_ids: List[str],
    db: Session = Depends(get_db)
) -> Dict:
    """Bulk approve messages (with default variant A)"""

    approved = 0

    for message_id in message_ids:
        message = db.query(Message).filter(Message.id == message_id).first()

        if message:
            message.status = "approved"
            approved += 1

    db.commit()

    return {
        "total": len(message_ids),
        "approved": approved
    }


@router.get("/export/csv")
async def export_messages_csv(
    campaign_id: Optional[str] = None,
    status: str = "approved",
    db: Session = Depends(get_db)
) -> Dict:
    """Export messages to CSV format"""

    query = db.query(Message).filter(Message.status == status)

    if campaign_id:
        query = query.filter(Message.campaign_id == campaign_id)

    messages = query.all()

    # Generate CSV data
    csv_rows = []
    for message in messages:
        from ..models import Customer
        customer = db.query(Customer).filter(Customer.id == message.customer_id).first()

        if customer:
            csv_rows.append({
                "customer_id": str(customer.id),
                "phone": customer.phone or "",
                "email": customer.email or "",
                "message_text": message.message_text,
                "variant_id": message.variant_id,
                "send_time": message.send_time.isoformat() if message.send_time else "",
                "channel": message.channel,
                "campaign_id": str(message.campaign_id) if message.campaign_id else ""
            })

    return {
        "total": len(csv_rows),
        "data": csv_rows
    }
