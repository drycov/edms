import asyncio

from app.application.services.escalation_service import EscalationService
from app.infrastructure.persistence.session import AsyncSessionFactory


async def run_once(limit: int = 100) -> int:
    async with AsyncSessionFactory() as session:
        tasks = await EscalationService(session).escalate_overdue_tasks(limit=limit)
        return len(tasks)


if __name__ == "__main__":
    escalated_count = asyncio.run(run_once())
    print(f"Escalated {escalated_count} overdue task(s)")
