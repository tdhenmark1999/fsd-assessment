import asyncio
import logging
import random
import time

from faker import Faker
from sqlalchemy import text

from app.database import async_session, engine
from app.models import Base, Product

logger = logging.getLogger(__name__)
fake = Faker()

CATEGORIES = [
    "Electronics",
    "Clothing",
    "Home & Kitchen",
    "Sports & Outdoors",
    "Books",
    "Toys & Games",
    "Health & Beauty",
    "Automotive",
    "Garden & Outdoor",
    "Office Supplies",
]

BRANDS = [
    "TechPro",
    "StyleCraft",
    "HomeEssentials",
    "ActiveGear",
    "ReadMore",
    "FunFactory",
    "WellnessPlus",
    "AutoParts Co",
    "GreenThumb",
    "OfficeMaster",
    "PrimeChoice",
    "ValueBrand",
    "LuxeLine",
    "EcoSmart",
    "SwiftEdge",
]


def generate_products(count: int, start: int = 0) -> list[dict]:
    products = []
    for i in range(count):
        category = random.choice(CATEGORIES)
        products.append(
            {
                "name": f"{fake.catch_phrase()} {fake.word().capitalize()}",
                "sku": f"SKU-{start + i + 1:06d}",
                "description": fake.paragraph(nb_sentences=3),
                "category": category,
                "price": round(random.uniform(1.99, 999.99), 2),
                "stock_quantity": random.randint(0, 5000),
                "rating": round(random.uniform(1.0, 5.0), 1),
                "brand": random.choice(BRANDS),
            }
        )
    return products


async def seed_database(count: int = 100_000):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as session:
        result = await session.execute(text("SELECT COUNT(*) FROM products"))
        existing = result.scalar() or 0
        if existing >= count:
            logger.info(f"Database already has {existing} products, skipping seed.")
            return
        if existing > 0:
            logger.info(f"Partial seed detected ({existing} rows). Clearing and re-seeding...")
            await session.execute(text("TRUNCATE products RESTART IDENTITY"))
            await session.commit()

    logger.info(f"Seeding {count} products...")
    start = time.time()

    batch_size = 5000
    for offset in range(0, count, batch_size):
        batch_count = min(batch_size, count - offset)
        products = generate_products(batch_count, start=offset)

        async with async_session() as session:
            await session.execute(Product.__table__.insert(), products)
            await session.commit()

        logger.info(f"  Seeded {offset + batch_count}/{count} products...")

    elapsed = time.time() - start
    logger.info(f"Seeding complete in {elapsed:.1f}s")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(seed_database())
