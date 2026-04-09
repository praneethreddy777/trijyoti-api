import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.seed_tags import seed_tags
from scripts.seed_syllabus import seed_syllabus
from scripts.seed_topics import seed_topics

async def run_all():
    print("\n═══════════════════════════════════")
    print("  TRIJYOTHI AI — Database Seeding")
    print("═══════════════════════════════════\n")

    print("Step 1: Seeding tags...")
    await seed_tags()

    print("\nStep 2: Seeding syllabus...")
    await seed_syllabus()

    print("\nStep 3: Seeding topic hierarchy...")
    await seed_topics()

    print("\n═══════════════════════════════════")
    print("  All seeding complete ✅")
    print("═══════════════════════════════════\n")

if __name__ == "__main__":
    asyncio.run(run_all())