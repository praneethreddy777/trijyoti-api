import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import select
from app.models.topic import TopicHierarchy, Tag, TopicTag
from scripts.db_session import AsyncSessionLocal

TOPIC_DATA = [
    # GEOGRAPHY
    ("Geography", "Physical Geography", None, 2, ["GS1"], ["prelims", "mains"], True, ["physical-geography", "gs1"]),
    ("Geography", "Physical Geography", "Geomorphology", 3, ["GS1"], ["prelims", "mains"], True, ["physical-geography", "gs1"]),
    ("Geography", "Physical Geography", "Climatology", 3, ["GS1"], ["prelims", "mains"], True, ["physical-geography", "climate-change", "gs1"]),
    ("Geography", "Physical Geography", "Oceanography", 3, ["GS1"], ["prelims"], False, ["physical-geography", "gs1"]),
    ("Geography", "Climate", None, 2, ["GS1", "GS3"], ["prelims", "mains"], True, ["climate-change", "gs1", "gs3"]),
    ("Geography", "Climate", "Monsoon System", 3, ["GS1"], ["prelims", "mains"], True, ["monsoon", "climate-change", "indian-geography", "gs1"]),
    ("Geography", "Climate", "El Nino and La Nina", 3, ["GS1"], ["prelims", "mains"], True, ["el-nino", "monsoon", "climate-change", "gs1"]),
    ("Geography", "Climate", "Climate Change", 3, ["GS1", "GS3"], ["prelims", "mains"], True, ["climate-change", "environment", "gs1", "gs3"]),
    ("Geography", "Indian Geography", None, 2, ["GS1"], ["prelims", "mains"], True, ["indian-geography", "gs1"]),
    ("Geography", "Indian Geography", "Rivers and Drainage", 3, ["GS1"], ["prelims", "mains"], True, ["rivers", "indian-geography", "gs1"]),
    ("Geography", "Indian Geography", "Physiography of India", 3, ["GS1"], ["prelims", "mains"], True, ["indian-geography", "physical-geography", "gs1"]),
    ("Geography", "Indian Geography", "Agriculture", 3, ["GS1", "GS3"], ["prelims", "mains"], True, ["agriculture", "indian-geography", "gs1", "gs3"]),
    ("Geography", "Environment", None, 2, ["GS3"], ["prelims", "mains"], True, ["environment", "biodiversity", "gs3"]),
    ("Geography", "Environment", "Biodiversity", 3, ["GS3"], ["prelims", "mains"], True, ["biodiversity", "environment", "gs3"]),
    ("Geography", "Environment", "Disaster Management", 3, ["GS3"], ["prelims", "mains"], True, ["disasters", "environment", "gs3"]),

    # HISTORY
    ("History", "Ancient India", None, 2, ["GS1"], ["prelims", "mains"], True, ["ancient-india", "gs1"]),
    ("History", "Ancient India", "Indus Valley Civilization", 3, ["GS1"], ["prelims", "mains"], True, ["ancient-india", "art-culture", "gs1"]),
    ("History", "Ancient India", "Vedic Age", 3, ["GS1"], ["prelims", "mains"], True, ["ancient-india", "gs1"]),
    ("History", "Ancient India", "Buddhism and Jainism", 3, ["GS1"], ["prelims", "mains"], True, ["ancient-india", "art-culture", "gs1"]),
    ("History", "Medieval India", None, 2, ["GS1"], ["prelims", "mains"], True, ["medieval-india", "gs1"]),
    ("History", "Medieval India", "Delhi Sultanate", 3, ["GS1"], ["prelims", "mains"], True, ["medieval-india", "gs1"]),
    ("History", "Medieval India", "Mughal Empire", 3, ["GS1"], ["prelims", "mains"], True, ["medieval-india", "art-culture", "gs1"]),
    ("History", "Modern India", None, 2, ["GS1"], ["prelims", "mains"], True, ["modern-india", "freedom-struggle", "gs1"]),
    ("History", "Modern India", "British Rule in India", 3, ["GS1"], ["prelims", "mains"], True, ["modern-india", "gs1"]),
    ("History", "Modern India", "Freedom Struggle", 3, ["GS1"], ["prelims", "mains"], True, ["freedom-struggle", "modern-india", "gs1"]),
    ("History", "Modern India", "Post Independence India", 3, ["GS1"], ["mains"], True, ["post-independence", "modern-india", "gs1"]),
    ("History", "Art and Culture", None, 2, ["GS1"], ["prelims", "mains"], True, ["art-culture", "gs1"]),
    ("History", "Art and Culture", "Architecture", 3, ["GS1"], ["prelims"], True, ["art-culture", "ancient-india", "medieval-india", "gs1"]),
    ("History", "Art and Culture", "Classical Dance and Music", 3, ["GS1"], ["prelims"], True, ["art-culture", "gs1"]),

    # POLITY
    ("Polity", "Constitution", None, 2, ["GS2"], ["prelims", "mains"], True, ["constitution", "gs2"]),
    ("Polity", "Constitution", "Fundamental Rights", 3, ["GS2"], ["prelims", "mains"], True, ["fundamental-rights", "constitution", "gs2"]),
    ("Polity", "Constitution", "Directive Principles of State Policy", 3, ["GS2"], ["prelims", "mains"], True, ["dpsp", "constitution", "gs2"]),
    ("Polity", "Constitution", "Fundamental Duties", 3, ["GS2"], ["prelims"], False, ["constitution", "gs2"]),
    ("Polity", "Parliament", None, 2, ["GS2"], ["prelims", "mains"], True, ["parliament", "constitution", "gs2"]),
    ("Polity", "Parliament", "Structure of Parliament", 3, ["GS2"], ["prelims", "mains"], True, ["parliament", "gs2"]),
    ("Polity", "Parliament", "Legislative Process", 3, ["GS2"], ["prelims", "mains"], True, ["parliament", "gs2"]),
    ("Polity", "Judiciary", None, 2, ["GS2"], ["prelims", "mains"], True, ["judiciary", "constitution", "gs2"]),
    ("Polity", "Judiciary", "Supreme Court", 3, ["GS2"], ["prelims", "mains"], True, ["judiciary", "gs2"]),
    ("Polity", "Judiciary", "Judicial Review", 3, ["GS2"], ["mains"], True, ["judiciary", "constitution", "gs2"]),
    ("Polity", "Federalism", None, 2, ["GS2"], ["prelims", "mains"], True, ["federalism", "constitution", "gs2"]),
    ("Polity", "Local Governance", None, 2, ["GS2"], ["prelims", "mains"], True, ["local-governance", "governance", "gs2"]),
    ("Polity", "Elections", None, 2, ["GS2"], ["prelims", "mains"], True, ["elections", "constitution", "gs2"]),

    # ECONOMY
    ("Economy", "Indian Economy", None, 2, ["GS3"], ["prelims", "mains"], True, ["indian-economy", "gs3"]),
    ("Economy", "Indian Economy", "Economic Planning", 3, ["GS3"], ["prelims", "mains"], True, ["indian-economy", "gs3"]),
    ("Economy", "Indian Economy", "Agriculture Economy", 3, ["GS3"], ["prelims", "mains"], True, ["agriculture", "indian-economy", "gs3"]),
    ("Economy", "Banking and Finance", None, 2, ["GS3"], ["prelims", "mains"], True, ["banking", "rbi", "gs3"]),
    ("Economy", "Banking and Finance", "RBI and Monetary Policy", 3, ["GS3"], ["prelims", "mains"], True, ["rbi", "monetary-policy", "banking", "gs3"]),
    ("Economy", "Banking and Finance", "Fiscal Policy and Budget", 3, ["GS3"], ["prelims", "mains"], True, ["fiscal-policy", "budget", "gs3"]),
    ("Economy", "Government Schemes", None, 2, ["GS2", "GS3"], ["prelims", "mains"], True, ["schemes", "governance", "gs2", "gs3"]),

    # SCIENCE AND TECHNOLOGY
    ("Science", "Space Technology", None, 2, ["GS3"], ["prelims", "mains"], True, ["space", "isro", "gs3"]),
    ("Science", "Space Technology", "ISRO Missions", 3, ["GS3"], ["prelims", "mains"], True, ["space", "isro", "gs3"]),
    ("Science", "Biotechnology", None, 2, ["GS3"], ["prelims", "mains"], True, ["biotech", "gs3"]),
    ("Science", "IT and Cyber Security", None, 2, ["GS3"], ["prelims", "mains"], True, ["it-cyber", "ai-ml", "gs3"]),

    # ETHICS
    ("Ethics", "Ethics and Integrity", None, 2, ["GS4"], ["mains"], True, ["ethics-integrity", "gs4"]),
    ("Ethics", "Ethics and Integrity", "Ethical Theories", 3, ["GS4"], ["mains"], True, ["ethics-integrity", "gs4"]),
    ("Ethics", "Ethics and Integrity", "Attitude and Aptitude", 3, ["GS4"], ["mains"], True, ["aptitude", "ethics-integrity", "gs4"]),
    ("Ethics", "Ethics and Integrity", "Emotional Intelligence", 3, ["GS4"], ["mains"], True, ["emotional-intelligence", "ethics-integrity", "gs4"]),
    ("Ethics", "Civil Services Values", None, 2, ["GS4"], ["mains"], True, ["civil-services", "ethics-integrity", "gs4"]),
    ("Ethics", "Case Studies", None, 2, ["GS4"], ["mains"], True, ["case-studies", "ethics-integrity", "gs4"]),

    # INTERNATIONAL RELATIONS
    ("International Relations", "India's Foreign Policy", None, 2, ["GS2"], ["mains"], True, ["foreign-policy", "gs2"]),
    ("International Relations", "India's Foreign Policy", "India USA Relations", 3, ["GS2"], ["mains"], True, ["india-usa", "foreign-policy", "gs2"]),
    ("International Relations", "India's Foreign Policy", "India China Relations", 3, ["GS2"], ["mains"], True, ["india-china", "foreign-policy", "gs2"]),
    ("International Relations", "International Organizations", None, 2, ["GS2"], ["prelims", "mains"], True, ["un", "g20", "brics", "gs2"]),
    ("International Relations", "International Organizations", "United Nations", 3, ["GS2"], ["prelims", "mains"], True, ["un", "gs2"]),
    ("International Relations", "International Organizations", "G20 and BRICS", 3, ["GS2"], ["prelims", "mains"], True, ["g20", "brics", "gs2"]),
]

async def seed_topics():
    async with AsyncSessionLocal() as db:
        inserted = 0
        skipped  = 0
        for item in TOPIC_DATA:
            subject, topic, subtopic, level, gs_papers, exam_rel, high_wt, tag_names = item
            result = await db.execute(
                select(TopicHierarchy).where(
                    TopicHierarchy.subject  == subject,
                    TopicHierarchy.topic    == topic,
                    TopicHierarchy.subtopic == subtopic,
                )
            )
            existing = result.scalar_one_or_none()
            if existing:
                skipped += 1
                continue

            display_name = subtopic if subtopic else topic
            topic_node = TopicHierarchy(
                subject           = subject,
                topic             = topic,
                subtopic          = subtopic,
                level             = level,
                display_name      = display_name,
                gs_papers         = gs_papers,
                exam_relevance    = exam_rel,
                is_high_weightage = high_wt,
            )
            db.add(topic_node)
            await db.flush() 

            for tag_name in tag_names:
                tag_result = await db.execute(select(Tag).where(Tag.name == tag_name))
                tag = tag_result.scalar_one_or_none()
                if tag:
                    topic_tag = TopicTag(
                        topic_id   = topic_node.id,
                        tag_id     = tag.id,
                        is_primary = (tag_name == tag_names[0]),
                    )
                    db.add(topic_tag)
            inserted += 1

        await db.commit()
        print(f"Topics seeded: {inserted} inserted, {skipped} skipped")

if __name__ == "__main__":
    asyncio.run(seed_topics())