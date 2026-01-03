from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Dict
import aiofiles
import os

from ..database import get_db
from ..services import DataProcessor

router = APIRouter(prefix="/api/upload", tags=["upload"])

UPLOAD_DIR = "/tmp/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/shopify")
async def upload_shopify_data(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
) -> Dict:
    """Upload Shopify orders CSV"""

    # Save uploaded file
    file_path = os.path.join(UPLOAD_DIR, file.filename)

    async with aiofiles.open(file_path, 'wb') as f:
        content = await file.read()
        await f.write(content)

    # Process file
    processor = DataProcessor(db)
    result = processor.process_shopify_orders(file_path)

    # Clean up
    os.remove(file_path)

    return {
        "status": "success",
        "file": file.filename,
        **result
    }


@router.post("/appsflyer")
async def upload_appsflyer_data(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
) -> Dict:
    """Upload AppsFlyer events CSV"""

    file_path = os.path.join(UPLOAD_DIR, file.filename)

    async with aiofiles.open(file_path, 'wb') as f:
        content = await file.read()
        await f.write(content)

    processor = DataProcessor(db)
    result = processor.process_appsflyer_events(file_path)

    os.remove(file_path)

    return {
        "status": "success",
        "file": file.filename,
        **result
    }


@router.post("/netcore")
async def upload_netcore_data(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
) -> Dict:
    """Upload Netcore campaign history CSV"""

    file_path = os.path.join(UPLOAD_DIR, file.filename)

    async with aiofiles.open(file_path, 'wb') as f:
        content = await file.read()
        await f.write(content)

    processor = DataProcessor(db)
    result = processor.process_netcore_campaigns(file_path)

    os.remove(file_path)

    return {
        "status": "success",
        "file": file.filename,
        **result
    }


@router.post("/freshdesk")
async def upload_freshdesk_data(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
) -> Dict:
    """Upload Freshdesk support tickets CSV"""

    file_path = os.path.join(UPLOAD_DIR, file.filename)

    async with aiofiles.open(file_path, 'wb') as f:
        content = await file.read()
        await f.write(content)

    processor = DataProcessor(db)
    result = processor.process_freshdesk_tickets(file_path)

    os.remove(file_path)

    return {
        "status": "success",
        "file": file.filename,
        **result
    }


@router.post("/social")
async def upload_social_data(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
) -> Dict:
    """Upload social media engagement CSV"""

    file_path = os.path.join(UPLOAD_DIR, file.filename)

    async with aiofiles.open(file_path, 'wb') as f:
        content = await file.read()
        await f.write(content)

    processor = DataProcessor(db)
    result = processor.process_social_media_data(file_path)

    os.remove(file_path)

    return {
        "status": "success",
        "file": file.filename,
        **result
    }
