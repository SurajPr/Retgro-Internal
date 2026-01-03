from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import uuid
import json

from anthropic import Anthropic
from ..models import Customer, Message, MessageVariant, Campaign, Product
from ..config import get_settings

settings = get_settings()


class MessageGenerator:
    """Generate personalized messages using Claude API"""

    # Persona messaging themes
    PERSONA_THEMES = {
        "P1": {
            "tone": "warm, educational, family-oriented",
            "focus": "health benefits, family nutrition, traditional values",
            "cta_style": "soft, informative"
        },
        "P2": {
            "tone": "professional, aspirational, wellness-focused",
            "focus": "premium quality, convenience, health optimization",
            "cta_style": "direct, value-driven"
        },
        "P3": {
            "tone": "traditional, respectful, authentic",
            "focus": "traditional methods, bulk value, authenticity",
            "cta_style": "trust-building"
        },
        "P4": {
            "tone": "elegant, premium, celebratory",
            "focus": "gifting occasions, premium packaging, exclusivity",
            "cta_style": "occasion-based urgency"
        },
        "P5": {
            "tone": "knowledgeable, therapeutic, holistic",
            "focus": "Ayurvedic benefits, A2 quality, wellness rituals",
            "cta_style": "educational, lifestyle-focused"
        }
    }

    # Journey stage messaging focus
    STAGE_FOCUS = {
        "Awareness": "brand introduction, product education, value proposition",
        "Consideration": "product benefits, social proof, risk reduction",
        "Purchase": "purchase reinforcement, usage tips, community welcome",
        "Experience": "product tips, complementary products, feedback request",
        "Loyalty": "exclusive offers, new products, brand advocacy"
    }

    def __init__(self, db: Session):
        self.db = db
        self.client = Anthropic(api_key=settings.claude_api_key)

    async def generate_message(
        self,
        customer_id: str,
        campaign_id: Optional[str] = None,
        channel: str = "whatsapp",
        campaign_goal: str = "engagement"
    ) -> Dict:
        """Generate personalized message for a customer"""

        # Get customer
        customer = self.db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            return {"error": "Customer not found"}

        # Build context
        context = self._build_customer_context(customer)

        # Get product recommendations
        recommended_products = await self._get_product_recommendations(customer)

        # Build prompt
        prompt = self._build_prompt(
            customer=customer,
            context=context,
            recommended_products=recommended_products,
            channel=channel,
            campaign_goal=campaign_goal
        )

        # Generate variants using Claude
        variants = await self._generate_variants(prompt)

        # Create message record
        message = Message(
            id=uuid.uuid4(),
            customer_id=customer.id,
            campaign_id=campaign_id,
            message_text=variants[0]['text'],  # Default to first variant
            variant_id="A",
            channel=channel,
            status="draft",
            recommended_products=[p['id'] for p in recommended_products],
            metadata={
                "persona": customer.persona,
                "journey_stage": customer.journey_stage,
                "campaign_goal": campaign_goal,
                "generated_at": datetime.utcnow().isoformat()
            }
        )
        self.db.add(message)

        # Create variant records
        for i, variant in enumerate(variants):
            variant_label = chr(65 + i)  # A, B, C
            message_variant = MessageVariant(
                id=uuid.uuid4(),
                message_id=message.id,
                variant_label=variant_label,
                message_text=variant['text'],
                is_selected=(i == 0),  # First variant selected by default
                metadata=variant.get('metadata', {})
            )
            self.db.add(message_variant)

        self.db.commit()

        return {
            "message_id": str(message.id),
            "customer_id": str(customer.id),
            "variants": variants,
            "recommended_products": recommended_products
        }

    async def generate_batch_messages(
        self,
        customer_ids: List[str],
        campaign_id: str,
        channel: str = "whatsapp"
    ) -> Dict:
        """Generate messages for multiple customers"""

        results = []
        for customer_id in customer_ids:
            try:
                result = await self.generate_message(
                    customer_id=customer_id,
                    campaign_id=campaign_id,
                    channel=channel
                )
                results.append(result)
            except Exception as e:
                results.append({
                    "customer_id": customer_id,
                    "error": str(e)
                })

        return {
            "total": len(customer_ids),
            "successful": len([r for r in results if "error" not in r]),
            "failed": len([r for r in results if "error" in r]),
            "results": results
        }

    def _build_customer_context(self, customer: Customer) -> Dict:
        """Build context about customer for message generation"""

        # Get recent purchases
        from ..models import Order
        recent_orders = self.db.query(Order).filter(
            Order.customer_id == customer.id
        ).order_by(Order.order_date.desc()).limit(3).all()

        # Get recent events
        from ..models import Event
        recent_events = self.db.query(Event).filter(
            Event.customer_id == customer.id
        ).order_by(Event.timestamp.desc()).limit(5).all()

        return {
            "name": customer.name or "Valued Customer",
            "total_orders": customer.total_orders,
            "last_purchase_date": customer.last_purchase_date.strftime("%Y-%m-%d") if customer.last_purchase_date else None,
            "avg_order_value": customer.avg_order_value,
            "recent_products": [
                order.products for order in recent_orders if order.products
            ],
            "recent_activity": [
                {
                    "type": event.event_type,
                    "timestamp": event.timestamp.strftime("%Y-%m-%d")
                } for event in recent_events
            ]
        }

    async def _get_product_recommendations(self, customer: Customer, limit: int = 3) -> List[Dict]:
        """Get product recommendations for customer"""

        # Simple recommendation: get top products
        products = self.db.query(Product).limit(limit).all()

        return [
            {
                "id": str(product.id),
                "name": product.name,
                "price": product.price,
                "benefits": product.health_benefits
            }
            for product in products
        ]

    def _build_prompt(
        self,
        customer: Customer,
        context: Dict,
        recommended_products: List[Dict],
        channel: str,
        campaign_goal: str
    ) -> str:
        """Build prompt for Claude API"""

        persona = customer.persona or "P1"
        journey_stage = customer.journey_stage or "Awareness"

        persona_theme = self.PERSONA_THEMES.get(persona, self.PERSONA_THEMES["P1"])
        stage_focus = self.STAGE_FOCUS.get(journey_stage, "product introduction")

        # Character limits by channel
        char_limits = {
            "whatsapp": "120-150 characters",
            "sms": "140 characters",
            "email": "300-400 characters",
            "push": "100 characters"
        }

        prompt = f"""Generate a personalized {channel} message for a customer with the following profile:

**Customer Profile:**
- Name: {context['name']}
- Persona: {persona} ({self.PERSONA_THEMES[persona]})
- Journey Stage: {journey_stage}
- Purchase History: {context['total_orders']} orders
- Last Purchase: {context['last_purchase_date'] or 'Never'}
- Average Order Value: ₹{context['avg_order_value']:.0f}

**Recent Activity:**
{json.dumps(context['recent_activity'], indent=2)}

**Campaign Goal:** {campaign_goal}

**Messaging Guidelines:**
- Tone: {persona_theme['tone']}
- Focus: {persona_theme['focus']}
- CTA Style: {persona_theme['cta_style']}
- Journey Stage Focus: {stage_focus}

**Recommended Products to Mention:**
{json.dumps(recommended_products, indent=2)}

**Requirements:**
1. Length: {char_limits.get(channel, '150 characters')} (optimal for {channel})
2. Personalization: Use customer's name and reference past purchases naturally if relevant
3. Product Integration: Weave in 1-2 recommended products naturally
4. Tone Match: Strictly follow persona tone guidelines
5. CTA: Include one clear, soft call-to-action
6. Avoid: Excessive punctuation, multiple CTAs, salesy language

**Output Format:**
Generate 3 distinct variants for A/B testing in JSON format:

```json
[
  {{
    "variant": "A",
    "type": "product-focused",
    "text": "message text here"
  }},
  {{
    "variant": "B",
    "type": "benefit-focused",
    "text": "message text here"
  }},
  {{
    "variant": "C",
    "type": "urgency-scarcity",
    "text": "message text here"
  }}
]
```

Generate the 3 message variants now:"""

        return prompt

    async def _generate_variants(self, prompt: str) -> List[Dict]:
        """Generate message variants using Claude API"""

        try:
            response = self.client.messages.create(
                model=settings.claude_model,
                max_tokens=1000,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            # Parse response
            response_text = response.content[0].text

            # Extract JSON from response
            variants = self._parse_variants_from_response(response_text)

            return variants

        except Exception as e:
            # Fallback variants
            return [
                {
                    "variant": "A",
                    "type": "fallback",
                    "text": "Thank you for being a valued customer! Check out our latest products.",
                    "metadata": {"error": str(e)}
                }
            ]

    def _parse_variants_from_response(self, response_text: str) -> List[Dict]:
        """Parse variants from Claude API response"""

        try:
            # Try to find JSON in response
            import re
            json_match = re.search(r'\[[\s\S]*\]', response_text)

            if json_match:
                variants_data = json.loads(json_match.group())

                return [
                    {
                        "variant": v.get("variant", chr(65 + i)),
                        "type": v.get("type", "generic"),
                        "text": v.get("text", ""),
                        "metadata": v
                    }
                    for i, v in enumerate(variants_data)
                ]

        except Exception as e:
            pass

        # Fallback: split by lines
        lines = [line.strip() for line in response_text.split('\n') if line.strip() and not line.startswith('{')]

        return [
            {
                "variant": chr(65 + i),
                "type": "parsed",
                "text": line,
                "metadata": {}
            }
            for i, line in enumerate(lines[:3])
        ]
