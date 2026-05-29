import asyncio

from app.application.services.integration_service import IntegrationDispatcher
from app.infrastructure.persistence.session import AsyncSessionFactory


async def run_once(limit: int = 100) -> int:
    async with AsyncSessionFactory() as session:
        return await IntegrationDispatcher(session).dispatch_due(limit=limit)


if __name__ == "__main__":
    delivered_count = asyncio.run(run_once())
    print(f"Delivered {delivered_count} integration event(s)")
