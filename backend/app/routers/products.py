from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Dict, List, Optional
import pandas as pd
import aiofiles
import os
import uuid

from ..database import get_db
from ..models import Product
from ..services import RecommendationEngine

router = APIRouter(prefix="/api/products", tags=["products"])

UPLOAD_DIR = "/tmp/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/upload")
async def upload_product_catalog(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
) -> Dict:
    """Upload product catalog CSV"""

    # Save uploaded file
    file_path = os.path.join(UPLOAD_DIR, file.filename)

    async with aiofiles.open(file_path, 'wb') as f:
        content = await file.read()
        await f.write(content)

    # Parse CSV
    df = pd.read_csv(file_path)

    products_created = 0

    for _, row in df.iterrows():
        # Parse persona fit (expecting JSON string)
        persona_fit = None
        if 'persona_fit' in row and pd.notna(row['persona_fit']):
            try:
                import json
                persona_fit = json.loads(row['persona_fit'])
            except:
                pass

        # Parse health benefits
        health_benefits = None
        if 'health_benefits' in row and pd.notna(row['health_benefits']):
            try:
                import json
                health_benefits = json.loads(row['health_benefits'])
            except:
                # If not JSON, split by comma
                health_benefits = [b.strip() for b in str(row['health_benefits']).split(',')]

        product = Product(
            id=uuid.uuid4(),
            name=row.get('name', ''),
            category=row.get('category', ''),
            sku=row.get('sku', f"SKU-{uuid.uuid4().hex[:8]}"),
            price=float(row.get('price', 0)),
            description=row.get('description'),
            health_benefits=health_benefits,
            processing_method=row.get('processing_method'),
            persona_fit=persona_fit
        )

        db.add(product)
        products_created += 1

    db.commit()

    # Clean up
    os.remove(file_path)

    return {
        "status": "success",
        "products_created": products_created
    }


@router.get("/")
async def get_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, le=1000),
    category: Optional[str] = None,
    db: Session = Depends(get_db)
) -> Dict:
    """Get products"""

    query = db.query(Product)

    if category:
        query = query.filter(Product.category == category)

    total = query.count()
    products = query.offset(skip).limit(limit).all()

    return {
        "total": total,
        "products": [
            {
                "id": str(p.id),
                "name": p.name,
                "category": p.category,
                "sku": p.sku,
                "price": p.price,
                "health_benefits": p.health_benefits,
                "persona_fit": p.persona_fit
            }
            for p in products
        ]
    }


@router.get("/{product_id}")
async def get_product(
    product_id: str,
    db: Session = Depends(get_db)
) -> Dict:
    """Get product by ID"""

    product = db.query(Product).filter(Product.id == product_id).first()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    return {
        "id": str(product.id),
        "name": product.name,
        "category": product.category,
        "sku": product.sku,
        "price": product.price,
        "description": product.description,
        "health_benefits": product.health_benefits,
        "processing_method": product.processing_method,
        "persona_fit": product.persona_fit,
        "created_at": product.created_at.isoformat()
    }


@router.get("/recommend/{customer_id}")
async def recommend_products(
    customer_id: str,
    num_recommendations: int = Query(3, ge=1, le=10),
    method: str = Query("hybrid", regex="^(vector|collaborative|persona|hybrid)$"),
    db: Session = Depends(get_db)
) -> Dict:
    """Get product recommendations for customer"""

    engine = RecommendationEngine(db)
    recommendations = await engine.recommend_products(
        customer_id=customer_id,
        num_recommendations=num_recommendations,
        method=method
    )

    return {
        "customer_id": customer_id,
        "method": method,
        "recommendations": recommendations
    }
