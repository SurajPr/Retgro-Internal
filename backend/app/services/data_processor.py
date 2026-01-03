import pandas as pd
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from datetime import datetime
import uuid

from ..models import Customer, Order, Event


class DataProcessor:
    """Process CSV uploads and create/update customer records"""

    def __init__(self, db: Session):
        self.db = db

    def resolve_customer_identity(self, email: Optional[str], phone: Optional[str]) -> Customer:
        """
        Resolve customer identity by email or phone.
        Creates new customer if not found.
        """
        customer = None

        # Try to match by email first
        if email:
            customer = self.db.query(Customer).filter(Customer.email == email).first()

        # If not found, try phone
        if not customer and phone:
            customer = self.db.query(Customer).filter(Customer.phone == phone).first()

        # Create new customer if not found
        if not customer:
            customer = Customer(
                id=uuid.uuid4(),
                email=email,
                phone=phone,
                created_at=datetime.utcnow()
            )
            self.db.add(customer)
            self.db.commit()
            self.db.refresh(customer)

        # Update missing fields
        if email and not customer.email:
            customer.email = email
        if phone and not customer.phone:
            customer.phone = phone

        self.db.commit()
        return customer

    def process_shopify_orders(self, file_path: str) -> Dict:
        """Process Shopify orders CSV"""
        df = pd.read_csv(file_path)

        orders_created = 0
        customers_updated = 0

        for _, row in df.iterrows():
            # Resolve customer
            customer = self.resolve_customer_identity(
                email=row.get('email'),
                phone=row.get('phone')
            )

            # Create order
            order = Order(
                id=uuid.uuid4(),
                customer_id=customer.id,
                order_date=pd.to_datetime(row.get('order_date', datetime.utcnow())),
                total_amount=float(row.get('total_amount', 0)),
                products=self._parse_products(row.get('products')),
                status=row.get('status', 'completed')
            )
            self.db.add(order)
            orders_created += 1

            # Update customer metrics
            self._update_customer_metrics(customer)
            customers_updated += 1

        self.db.commit()

        return {
            "orders_created": orders_created,
            "customers_updated": customers_updated
        }

    def process_appsflyer_events(self, file_path: str) -> Dict:
        """Process AppsFlyer events CSV"""
        df = pd.read_csv(file_path)

        events_created = 0

        for _, row in df.iterrows():
            # Resolve customer
            customer = self.resolve_customer_identity(
                email=row.get('email'),
                phone=row.get('phone')
            )

            # Create event
            event = Event(
                id=uuid.uuid4(),
                customer_id=customer.id,
                event_type=row.get('event_type', 'app_event'),
                event_data={
                    'event_name': row.get('event_name'),
                    'event_value': row.get('event_value'),
                    'app_id': row.get('app_id'),
                },
                timestamp=pd.to_datetime(row.get('timestamp', datetime.utcnow())),
                source='appsflyer'
            )
            self.db.add(event)
            events_created += 1

        self.db.commit()

        return {"events_created": events_created}

    def process_netcore_campaigns(self, file_path: str) -> Dict:
        """Process Netcore campaign history CSV"""
        df = pd.read_csv(file_path)

        events_created = 0

        for _, row in df.iterrows():
            customer = self.resolve_customer_identity(
                email=row.get('email'),
                phone=row.get('phone')
            )

            # Track as engagement event
            event = Event(
                id=uuid.uuid4(),
                customer_id=customer.id,
                event_type=f"campaign_{row.get('action', 'sent')}",  # sent, opened, clicked
                event_data={
                    'campaign_id': row.get('campaign_id'),
                    'campaign_name': row.get('campaign_name'),
                    'channel': row.get('channel', 'whatsapp'),
                },
                timestamp=pd.to_datetime(row.get('timestamp', datetime.utcnow())),
                source='netcore'
            )
            self.db.add(event)
            events_created += 1

        self.db.commit()

        return {"events_created": events_created}

    def process_freshdesk_tickets(self, file_path: str) -> Dict:
        """Process Freshdesk support tickets CSV"""
        df = pd.read_csv(file_path)

        events_created = 0

        for _, row in df.iterrows():
            customer = self.resolve_customer_identity(
                email=row.get('email'),
                phone=row.get('phone')
            )

            # Track as support event
            event = Event(
                id=uuid.uuid4(),
                customer_id=customer.id,
                event_type='support_ticket',
                event_data={
                    'ticket_id': row.get('ticket_id'),
                    'subject': row.get('subject'),
                    'status': row.get('status'),
                    'priority': row.get('priority'),
                    'category': row.get('category'),
                },
                timestamp=pd.to_datetime(row.get('created_at', datetime.utcnow())),
                source='freshdesk'
            )
            self.db.add(event)
            events_created += 1

        self.db.commit()

        return {"events_created": events_created}

    def process_social_media_data(self, file_path: str) -> Dict:
        """Process social media engagement CSV"""
        df = pd.read_csv(file_path)

        events_created = 0

        for _, row in df.iterrows():
            customer = self.resolve_customer_identity(
                email=row.get('email'),
                phone=row.get('phone')
            )

            event = Event(
                id=uuid.uuid4(),
                customer_id=customer.id,
                event_type=f"social_{row.get('engagement_type', 'interaction')}",
                event_data={
                    'platform': row.get('platform'),
                    'post_id': row.get('post_id'),
                    'engagement_type': row.get('engagement_type'),  # like, comment, share
                },
                timestamp=pd.to_datetime(row.get('timestamp', datetime.utcnow())),
                source='social_media'
            )
            self.db.add(event)
            events_created += 1

        self.db.commit()

        return {"events_created": events_created}

    def _parse_products(self, products_str) -> List[Dict]:
        """Parse products from string/JSON"""
        if pd.isna(products_str):
            return []

        # Try to parse as JSON
        try:
            import json
            return json.loads(products_str)
        except:
            # If not JSON, return as simple list
            return [{"name": str(products_str)}]

    def _update_customer_metrics(self, customer: Customer):
        """Update customer purchase metrics"""
        orders = self.db.query(Order).filter(Order.customer_id == customer.id).all()

        if orders:
            customer.total_orders = len(orders)
            customer.total_revenue = sum(o.total_amount for o in orders)
            customer.avg_order_value = customer.total_revenue / customer.total_orders

            order_dates = [o.order_date for o in orders if o.order_date]
            if order_dates:
                customer.first_purchase_date = min(order_dates)
                customer.last_purchase_date = max(order_dates)

        customer.updated_at = datetime.utcnow()
        self.db.commit()
