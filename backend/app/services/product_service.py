import hashlib
import json
import logging

import redis.asyncio as redis
from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models import Product
from app.schemas import PaginatedProducts, ProductOut

logger = logging.getLogger(__name__)

redis_client = redis.from_url(settings.redis_url, decode_responses=True)

CACHE_TTL = 60


def _cache_key(prefix: str, **kwargs) -> str:
    raw = json.dumps(kwargs, sort_keys=True)
    h = hashlib.md5(raw.encode()).hexdigest()
    return f"{prefix}:{h}"


def _apply_filters(
    query: Select,
    search: str | None,
    category: str | None,
    min_price: float | None,
    max_price: float | None,
) -> Select:
    if search:
        pattern = f"%{search}%"
        query = query.where(
            Product.name.ilike(pattern) | Product.brand.ilike(pattern)
        )
    if category:
        query = query.where(Product.category == category)
    if min_price is not None:
        query = query.where(Product.price >= min_price)
    if max_price is not None:
        query = query.where(Product.price <= max_price)
    return query


async def get_products(
    db: AsyncSession,
    page: int = 1,
    page_size: int = 50,
    search: str | None = None,
    category: str | None = None,
    sort_by: str = "id",
    sort_order: str = "asc",
    min_price: float | None = None,
    max_price: float | None = None,
) -> PaginatedProducts:
    cache_key = _cache_key(
        "products",
        page=page,
        page_size=page_size,
        search=search,
        category=category,
        sort_by=sort_by,
        sort_order=sort_order,
        min_price=min_price,
        max_price=max_price,
    )

    try:
        cached = await redis_client.get(cache_key)
        if cached:
            return PaginatedProducts.model_validate_json(cached)
    except Exception:
        logger.warning("Redis unavailable, skipping cache")

    count_query = select(func.count()).select_from(Product)
    count_query = _apply_filters(count_query, search, category, min_price, max_price)
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    allowed_sort = {"id", "name", "price", "rating", "stock_quantity", "created_at", "brand", "category"}
    if sort_by not in allowed_sort:
        sort_by = "id"

    sort_column = getattr(Product, sort_by)
    order = sort_column.desc() if sort_order == "desc" else sort_column.asc()

    query = select(Product).order_by(order)
    query = _apply_filters(query, search, category, min_price, max_price)
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    products = result.scalars().all()

    total_pages = max(1, (total + page_size - 1) // page_size)

    response = PaginatedProducts(
        items=[ProductOut.model_validate(p) for p in products],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )

    try:
        await redis_client.set(cache_key, response.model_dump_json(), ex=CACHE_TTL)
    except Exception:
        pass

    return response


async def get_product_by_id(db: AsyncSession, product_id: int) -> Product | None:
    cache_key = f"product:{product_id}"

    try:
        cached = await redis_client.get(cache_key)
        if cached:
            return ProductOut.model_validate_json(cached)
    except Exception:
        pass

    result = await db.execute(select(Product).where(Product.id == product_id))
    product = result.scalar_one_or_none()

    if product:
        try:
            out = ProductOut.model_validate(product)
            await redis_client.set(cache_key, out.model_dump_json(), ex=CACHE_TTL)
        except Exception:
            pass

    return product


async def get_categories(db: AsyncSession) -> list[str]:
    cache_key = "categories"

    try:
        cached = await redis_client.get(cache_key)
        if cached:
            return json.loads(cached)
    except Exception:
        pass

    result = await db.execute(
        select(Product.category).distinct().order_by(Product.category)
    )
    categories = [row[0] for row in result.all()]

    try:
        await redis_client.set(cache_key, json.dumps(categories), ex=300)
    except Exception:
        pass

    return categories
