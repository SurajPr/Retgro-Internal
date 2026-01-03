from typing import List, Dict
from sqlalchemy.orm import Session
from sqlalchemy import text

from ..models import Customer, Product, Order


class RecommendationEngine:
    """Product recommendation using vector similarity and collaborative filtering"""

    def __init__(self, db: Session):
        self.db = db

    async def recommend_products(
        self,
        customer_id: str,
        num_recommendations: int = 3,
        method: str = "hybrid"
    ) -> List[Dict]:
        """
        Recommend products for a customer.

        Methods:
        - vector: Vector similarity based on past purchases
        - collaborative: Collaborative filtering
        - persona: Persona-based recommendations
        - hybrid: Combination of methods
        """

        customer = self.db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            return []

        if method == "vector":
            return await self._vector_recommendations(customer, num_recommendations)
        elif method == "collaborative":
            return await self._collaborative_recommendations(customer, num_recommendations)
        elif method == "persona":
            return await self._persona_recommendations(customer, num_recommendations)
        else:
            return await self._hybrid_recommendations(customer, num_recommendations)

    async def _vector_recommendations(self, customer: Customer, limit: int) -> List[Dict]:
        """Vector similarity-based recommendations using pgvector"""

        # Get customer's past products
        orders = self.db.query(Order).filter(Order.customer_id == customer.id).all()

        if not orders:
            # Return popular products for new customers
            return await self._get_popular_products(limit)

        # Extract product IDs from orders
        product_ids = []
        for order in orders:
            if order.products:
                for product in order.products:
                    if 'id' in product:
                        product_ids.append(product['id'])

        if not product_ids:
            return await self._get_popular_products(limit)

        # Get embeddings of past products
        past_products = self.db.query(Product).filter(
            Product.id.in_(product_ids)
        ).all()

        if not past_products or not any(p.embedding for p in past_products):
            return await self._get_popular_products(limit)

        # Calculate average embedding
        embeddings = [p.embedding for p in past_products if p.embedding]
        if not embeddings:
            return await self._get_popular_products(limit)

        # For simplicity, use the first embedding (in production, average them)
        avg_embedding = embeddings[0]

        # Find similar products using vector similarity
        # Exclude already purchased products
        query = text(f"""
            SELECT id, name, price, category,
                   1 - (embedding <=> :embedding) as similarity
            FROM products
            WHERE id NOT IN :product_ids
              AND embedding IS NOT NULL
            ORDER BY similarity DESC
            LIMIT :limit
        """)

        result = self.db.execute(
            query,
            {
                "embedding": str(avg_embedding),
                "product_ids": tuple(product_ids),
                "limit": limit
            }
        )

        recommendations = []
        for row in result:
            recommendations.append({
                "id": str(row[0]),
                "name": row[1],
                "price": row[2],
                "category": row[3],
                "similarity": row[4]
            })

        return recommendations

    async def _collaborative_recommendations(self, customer: Customer, limit: int) -> List[Dict]:
        """Collaborative filtering: Customers who bought X also bought Y"""

        # Get customer's product IDs
        orders = self.db.query(Order).filter(Order.customer_id == customer.id).all()

        product_ids = []
        for order in orders:
            if order.products:
                for product in order.products:
                    if 'id' in product:
                        product_ids.append(product['id'])

        if not product_ids:
            return await self._get_popular_products(limit)

        # Find other customers who bought the same products
        similar_customer_orders = self.db.query(Order).filter(
            Order.customer_id != customer.id
        ).all()

        # Count product co-occurrences
        product_scores = {}
        for order in similar_customer_orders:
            if order.products:
                order_product_ids = [p.get('id') for p in order.products if 'id' in p]

                # Check if this order contains any of customer's products
                has_common = any(pid in product_ids for pid in order_product_ids)

                if has_common:
                    # Score other products in this order
                    for pid in order_product_ids:
                        if pid not in product_ids:  # Exclude already purchased
                            product_scores[pid] = product_scores.get(pid, 0) + 1

        # Get top scored products
        top_product_ids = sorted(product_scores.items(), key=lambda x: x[1], reverse=True)[:limit]

        recommendations = []
        for product_id, score in top_product_ids:
            product = self.db.query(Product).filter(Product.id == product_id).first()
            if product:
                recommendations.append({
                    "id": str(product.id),
                    "name": product.name,
                    "price": product.price,
                    "category": product.category,
                    "score": score
                })

        return recommendations

    async def _persona_recommendations(self, customer: Customer, limit: int) -> List[Dict]:
        """Persona-based recommendations using persona_fit scores"""

        persona = customer.persona or "P1"

        # Query products with high persona fit
        # Assuming persona_fit is stored as JSON like {"P1": 0.9, "P2": 0.3}
        products = self.db.query(Product).all()

        # Score products by persona fit
        scored_products = []
        for product in products:
            if product.persona_fit and persona in product.persona_fit:
                scored_products.append({
                    "product": product,
                    "score": product.persona_fit[persona]
                })

        # Sort by score
        scored_products.sort(key=lambda x: x['score'], reverse=True)

        # Return top N
        recommendations = []
        for item in scored_products[:limit]:
            product = item['product']
            recommendations.append({
                "id": str(product.id),
                "name": product.name,
                "price": product.price,
                "category": product.category,
                "persona_fit": item['score']
            })

        return recommendations

    async def _hybrid_recommendations(self, customer: Customer, limit: int) -> List[Dict]:
        """Hybrid approach: Combine persona and collaborative filtering"""

        # Get both types
        persona_recs = await self._persona_recommendations(customer, limit)
        collab_recs = await self._collaborative_recommendations(customer, limit)

        # Merge and deduplicate
        seen_ids = set()
        recommendations = []

        # Alternate between sources
        for i in range(max(len(persona_recs), len(collab_recs))):
            if i < len(persona_recs):
                rec = persona_recs[i]
                if rec['id'] not in seen_ids:
                    recommendations.append(rec)
                    seen_ids.add(rec['id'])

            if i < len(collab_recs):
                rec = collab_recs[i]
                if rec['id'] not in seen_ids:
                    recommendations.append(rec)
                    seen_ids.add(rec['id'])

            if len(recommendations) >= limit:
                break

        return recommendations[:limit]

    async def _get_popular_products(self, limit: int) -> List[Dict]:
        """Fallback: Get popular products"""

        products = self.db.query(Product).limit(limit).all()

        return [
            {
                "id": str(product.id),
                "name": product.name,
                "price": product.price,
                "category": product.category
            }
            for product in products
        ]
