from .upload import router as upload_router
from .customers import router as customers_router
from .messages import router as messages_router
from .campaigns import router as campaigns_router
from .analytics import router as analytics_router
from .products import router as products_router

__all__ = [
    "upload_router",
    "customers_router",
    "messages_router",
    "campaigns_router",
    "analytics_router",
    "products_router",
]
