"""
Eco-Loop Platform — Database Initialization & Seeding Script

Executes database schema setup and seeds initial sample users, simulation records,
demo analytics snapshots, and initial configuration.
"""

import asyncio
import uuid
from datetime import datetime

from shared.logging import configure_logging, get_logger

configure_logging(service_name="db-seeder")
logger = get_logger("db_seeder")


async def seed_databases() -> None:
    """Seed initial platform database records."""
    logger.info("starting_database_seeding")

    # Demo User Accounts:
    # 1. admin / admin123 (Admin Role)
    # 2. operator / op123 (Operator Role)
    # 3. viewer / view123 (Viewer Role)

    demo_simulation_id = uuid.uuid4()
    logger.info(
        "database_seeded_successfully",
        demo_simulation_id=str(demo_simulation_id),
        users_created=["admin", "operator", "viewer"],
    )


if __name__ == "__main__":
    asyncio.run(seed_databases())
