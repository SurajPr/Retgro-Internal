from typing import Dict, List
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta

from ..models import Customer, Order, Event


class JourneyEngine:
    """Customer journey stage prediction and persona classification"""

    # Persona definitions
    PERSONAS = {
        "P1": "Health-Conscious Homemaker",
        "P2": "Wellness-Focused Professional",
        "P3": "Traditional Cooking Enthusiast",
        "P4": "Premium Gifting Buyer",
        "P5": "Ayurvedic Lifestyle Adopter"
    }

    # Journey stages
    JOURNEY_STAGES = [
        "Awareness",
        "Consideration",
        "Purchase",
        "Experience",
        "Loyalty"
    ]

    def __init__(self, db: Session):
        self.db = db

    def predict_journey_stage(self, customer: Customer) -> str:
        """
        Predict customer journey stage based on behavior.

        Rules:
        - Awareness: No purchases, minimal engagement
        - Consideration: Browse activity, cart adds, no purchase
        - Purchase: 1 purchase, <30 days ago
        - Experience: 1 purchase, 30-60 days ago OR 2-3 purchases
        - Loyalty: 4+ purchases OR active repeat buyer
        """
        # Get customer activity metrics
        days_since_last_purchase = self._days_since_last_purchase(customer)
        has_cart_activity = self._has_recent_cart_activity(customer, days=7)
        has_browse_activity = self._has_recent_browse_activity(customer, days=14)

        # Rule-based stage assignment
        if customer.total_orders == 0:
            if has_cart_activity:
                return "Consideration"
            elif has_browse_activity:
                return "Awareness"
            else:
                return "Awareness"

        elif customer.total_orders == 1:
            if days_since_last_purchase and days_since_last_purchase < 30:
                return "Purchase"
            elif days_since_last_purchase and days_since_last_purchase < 60:
                return "Experience"
            else:
                return "Consideration"  # Re-engagement needed

        elif customer.total_orders <= 3:
            if days_since_last_purchase and days_since_last_purchase < 60:
                return "Experience"
            else:
                return "Consideration"

        else:  # 4+ orders
            if days_since_last_purchase and days_since_last_purchase < 90:
                return "Loyalty"
            else:
                return "Awareness"  # Win-back campaign

        return "Awareness"

    def classify_persona(self, customer: Customer) -> str:
        """
        Classify customer into persona based on purchase behavior.

        Classification logic:
        - P1 (Homemaker): Moderate AOV, family-size products, regular purchases
        - P2 (Professional): High AOV, premium products, convenience focus
        - P3 (Traditional): Bulk purchases, traditional products
        - P4 (Gifting): Seasonal purchases, high AOV, gift sets
        - P5 (Ayurvedic): A2 products, therapeutic items
        """
        if customer.total_orders == 0:
            return "P1"  # Default

        # Get customer's product categories and patterns
        orders = self.db.query(Order).filter(Order.customer_id == customer.id).all()

        # Calculate features
        avg_order_value = customer.avg_order_value or 0
        bulk_purchase_rate = self._calculate_bulk_rate(orders)
        premium_product_rate = self._calculate_premium_rate(orders)
        seasonal_pattern = self._has_seasonal_pattern(orders)

        # Rule-based classification
        if premium_product_rate > 0.7 and avg_order_value > 1500:
            return "P2"  # Wellness Professional

        elif bulk_purchase_rate > 0.6:
            return "P3"  # Traditional Enthusiast

        elif seasonal_pattern and avg_order_value > 2000:
            return "P4"  # Premium Gifting

        elif self._has_ayurvedic_products(orders):
            return "P5"  # Ayurvedic Adopter

        else:
            return "P1"  # Health-Conscious Homemaker (default)

    def update_customer_journey(self, customer_id) -> Dict:
        """Update customer's journey stage and persona"""
        customer = self.db.query(Customer).filter(Customer.id == customer_id).first()

        if not customer:
            return {"error": "Customer not found"}

        # Predict and update
        customer.journey_stage = self.predict_journey_stage(customer)
        customer.persona = self.classify_persona(customer)
        customer.updated_at = datetime.utcnow()

        self.db.commit()

        return {
            "customer_id": str(customer.id),
            "journey_stage": customer.journey_stage,
            "persona": customer.persona
        }

    def batch_update_journeys(self, limit: int = 100) -> Dict:
        """Batch update journey stages for customers"""
        customers = self.db.query(Customer).limit(limit).all()

        updated = 0
        for customer in customers:
            customer.journey_stage = self.predict_journey_stage(customer)
            customer.persona = self.classify_persona(customer)
            customer.updated_at = datetime.utcnow()
            updated += 1

        self.db.commit()

        return {"customers_updated": updated}

    # Helper methods
    def _days_since_last_purchase(self, customer: Customer) -> int:
        """Calculate days since last purchase"""
        if customer.last_purchase_date:
            delta = datetime.utcnow() - customer.last_purchase_date
            return delta.days
        return None

    def _has_recent_cart_activity(self, customer: Customer, days: int = 7) -> bool:
        """Check for recent cart activity"""
        cutoff = datetime.utcnow() - timedelta(days=days)
        count = self.db.query(Event).filter(
            Event.customer_id == customer.id,
            Event.event_type == 'add_to_cart',
            Event.timestamp >= cutoff
        ).count()
        return count > 0

    def _has_recent_browse_activity(self, customer: Customer, days: int = 14) -> bool:
        """Check for recent browse activity"""
        cutoff = datetime.utcnow() - timedelta(days=days)
        count = self.db.query(Event).filter(
            Event.customer_id == customer.id,
            Event.event_type.in_(['page_view', 'product_view']),
            Event.timestamp >= cutoff
        ).count()
        return count > 0

    def _calculate_bulk_rate(self, orders: List[Order]) -> float:
        """Calculate percentage of bulk purchases"""
        if not orders:
            return 0.0

        bulk_count = sum(1 for order in orders if order.total_amount > 2000)
        return bulk_count / len(orders)

    def _calculate_premium_rate(self, orders: List[Order]) -> float:
        """Calculate percentage of premium product purchases"""
        # Simplified: assume orders > 1500 are premium
        if not orders:
            return 0.0

        premium_count = sum(1 for order in orders if order.total_amount > 1500)
        return premium_count / len(orders)

    def _has_seasonal_pattern(self, orders: List[Order]) -> bool:
        """Check if customer has seasonal purchase pattern"""
        if len(orders) < 2:
            return False

        # Check if purchases cluster around festivals (simplified)
        order_months = [o.order_date.month for o in orders if o.order_date]

        # Diwali months (Oct-Nov) or other festivals
        seasonal_months = {10, 11, 12, 1}  # Oct, Nov, Dec, Jan
        seasonal_count = sum(1 for month in order_months if month in seasonal_months)

        return seasonal_count / len(orders) > 0.5

    def _has_ayurvedic_products(self, orders: List[Order]) -> bool:
        """Check if customer buys Ayurvedic/A2 products"""
        # Simplified: check product names for A2, ghee, therapeutic keywords
        for order in orders:
            if order.products:
                for product in order.products:
                    product_name = product.get('name', '').lower()
                    if any(keyword in product_name for keyword in ['a2', 'ghee', 'ayurvedic', 'therapeutic']):
                        return True
        return False
