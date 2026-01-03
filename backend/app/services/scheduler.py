from typing import Dict, List
from sqlalchemy.orm import Session
from sqlalchemy import and_
from datetime import datetime, timedelta
import redis
from rq import Queue
from apscheduler.schedulers.background import BackgroundScheduler

from ..models import Customer, Campaign, Message
from ..config import get_settings
from .message_generator import MessageGenerator

settings = get_settings()


class CampaignScheduler:
    """Campaign automation and scheduling using Redis queue"""

    def __init__(self, db: Session):
        self.db = db
        self.redis_conn = redis.from_url(settings.redis_url)
        self.queue = Queue(connection=self.redis_conn)
        self.scheduler = BackgroundScheduler()

    def start_scheduler(self):
        """Start the background scheduler for automated campaigns"""

        # Run automated campaigns every 3 hours
        self.scheduler.add_job(
            func=self.trigger_automated_campaigns,
            trigger='interval',
            hours=3,
            id='automated_campaigns'
        )

        self.scheduler.start()

    def stop_scheduler(self):
        """Stop the background scheduler"""
        self.scheduler.shutdown()

    def trigger_automated_campaigns(self) -> Dict:
        """Main function to trigger all automated campaign types"""

        results = {
            "cart_abandonment": self._trigger_cart_abandonment(),
            "re_engagement": self._trigger_re_engagement(),
            "post_purchase": self._trigger_post_purchase(),
            "loyalty_rewards": self._trigger_loyalty_rewards()
        }

        return results

    def _trigger_cart_abandonment(self) -> Dict:
        """Trigger cart abandonment campaign for customers with abandoned carts > 24 hours"""

        # Find customers with cart activity but no purchase in last 24 hours
        cutoff_time = datetime.utcnow() - timedelta(hours=24)

        from ..models import Event
        cart_events = self.db.query(Event).filter(
            and_(
                Event.event_type == 'add_to_cart',
                Event.timestamp <= cutoff_time
            )
        ).all()

        eligible_customers = []
        for event in cart_events:
            customer = self.db.query(Customer).filter(Customer.id == event.customer_id).first()

            if customer:
                # Check if customer has purchased since cart add
                has_purchased = self.db.query(Message).filter(
                    and_(
                        Message.customer_id == customer.id,
                        Message.created_at > event.timestamp,
                        Message.status == 'sent'
                    )
                ).first()

                if not has_purchased:
                    eligible_customers.append(customer)

        # Create campaign
        if eligible_customers:
            campaign = Campaign(
                name=f"Cart Abandonment - {datetime.utcnow().strftime('%Y-%m-%d')}",
                campaign_type="cart_abandonment",
                status="active",
                is_automated=True
            )
            self.db.add(campaign)
            self.db.commit()

            # Queue message generation for eligible customers
            for customer in eligible_customers[:100]:  # Limit to 100 per run
                self.queue.enqueue(
                    'app.services.message_generator.MessageGenerator.generate_message',
                    customer_id=str(customer.id),
                    campaign_id=str(campaign.id),
                    campaign_goal="cart_recovery"
                )

            return {
                "campaign_id": str(campaign.id),
                "eligible_customers": len(eligible_customers),
                "queued": min(len(eligible_customers), 100)
            }

        return {"eligible_customers": 0}

    def _trigger_re_engagement(self) -> Dict:
        """Re-engage customers with no purchase in last 30 days"""

        cutoff_date = datetime.utcnow() - timedelta(days=30)

        # Find inactive customers
        inactive_customers = self.db.query(Customer).filter(
            Customer.last_purchase_date <= cutoff_date
        ).limit(100).all()

        if inactive_customers:
            campaign = Campaign(
                name=f"Re-engagement - {datetime.utcnow().strftime('%Y-%m-%d')}",
                campaign_type="re_engagement",
                status="active",
                is_automated=True
            )
            self.db.add(campaign)
            self.db.commit()

            # Queue messages
            for customer in inactive_customers:
                self.queue.enqueue(
                    'app.services.message_generator.MessageGenerator.generate_message',
                    customer_id=str(customer.id),
                    campaign_id=str(campaign.id),
                    campaign_goal="win_back"
                )

            return {
                "campaign_id": str(campaign.id),
                "eligible_customers": len(inactive_customers),
                "queued": len(inactive_customers)
            }

        return {"eligible_customers": 0}

    def _trigger_post_purchase(self) -> Dict:
        """Send post-purchase engagement to recent buyers (7-14 days ago)"""

        start_date = datetime.utcnow() - timedelta(days=14)
        end_date = datetime.utcnow() - timedelta(days=7)

        # Find customers with purchases in that window
        recent_buyers = self.db.query(Customer).filter(
            and_(
                Customer.last_purchase_date >= start_date,
                Customer.last_purchase_date <= end_date
            )
        ).limit(100).all()

        if recent_buyers:
            campaign = Campaign(
                name=f"Post-Purchase - {datetime.utcnow().strftime('%Y-%m-%d')}",
                campaign_type="post_purchase",
                status="active",
                is_automated=True
            )
            self.db.add(campaign)
            self.db.commit()

            for customer in recent_buyers:
                self.queue.enqueue(
                    'app.services.message_generator.MessageGenerator.generate_message',
                    customer_id=str(customer.id),
                    campaign_id=str(campaign.id),
                    campaign_goal="cross_sell"
                )

            return {
                "campaign_id": str(campaign.id),
                "eligible_customers": len(recent_buyers),
                "queued": len(recent_buyers)
            }

        return {"eligible_customers": 0}

    def _trigger_loyalty_rewards(self) -> Dict:
        """Send loyalty rewards to high-value customers"""

        # Find loyalty customers (4+ orders)
        loyalty_customers = self.db.query(Customer).filter(
            and_(
                Customer.journey_stage == "Loyalty",
                Customer.total_orders >= 4
            )
        ).limit(50).all()

        if loyalty_customers:
            campaign = Campaign(
                name=f"Loyalty Rewards - {datetime.utcnow().strftime('%Y-%m-%d')}",
                campaign_type="loyalty",
                status="active",
                is_automated=True
            )
            self.db.add(campaign)
            self.db.commit()

            for customer in loyalty_customers:
                self.queue.enqueue(
                    'app.services.message_generator.MessageGenerator.generate_message',
                    customer_id=str(customer.id),
                    campaign_id=str(campaign.id),
                    campaign_goal="loyalty_appreciation"
                )

            return {
                "campaign_id": str(campaign.id),
                "eligible_customers": len(loyalty_customers),
                "queued": len(loyalty_customers)
            }

        return {"eligible_customers": 0}

    def schedule_campaign(
        self,
        campaign_id: str,
        send_time: datetime,
        customer_ids: List[str]
    ) -> Dict:
        """Schedule a campaign for specific send time"""

        # Calculate delay
        delay = (send_time - datetime.utcnow()).total_seconds()

        if delay < 0:
            return {"error": "Send time must be in the future"}

        # Queue message generation with delay
        for customer_id in customer_ids:
            self.queue.enqueue_in(
                timedelta(seconds=delay),
                'app.services.message_generator.MessageGenerator.generate_message',
                customer_id=customer_id,
                campaign_id=campaign_id
            )

        return {
            "scheduled": len(customer_ids),
            "send_time": send_time.isoformat()
        }

    def get_queue_status(self) -> Dict:
        """Get status of the Redis queue"""

        return {
            "queued_jobs": len(self.queue),
            "failed_jobs": len(self.queue.failed_job_registry),
            "finished_jobs": len(self.queue.finished_job_registry)
        }
