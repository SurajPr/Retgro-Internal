from typing import List
from anthropic import Anthropic
from ..config import get_settings

settings = get_settings()


async def generate_embedding(text: str) -> List[float]:
    """
    Generate embeddings for text using Claude API.

    Note: Claude doesn't have a direct embeddings endpoint yet,
    so this is a placeholder. In production, you might use:
    - Voyage AI embeddings
    - OpenAI embeddings
    - Cohere embeddings
    - Local models (sentence-transformers)
    """

    # Placeholder: Return zero vector
    # In production, replace with actual embedding service
    return [0.0] * 1536


async def generate_product_embeddings(products: List[dict]) -> List[List[float]]:
    """Generate embeddings for multiple products"""

    embeddings = []

    for product in products:
        # Combine product info into text
        text = f"{product.get('name', '')} {product.get('description', '')} {product.get('category', '')}"

        embedding = await generate_embedding(text)
        embeddings.append(embedding)

    return embeddings
