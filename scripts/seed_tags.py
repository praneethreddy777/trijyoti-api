import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.topic import Tag
from scripts.db_session import AsyncSessionLocal

TAGS = [
    # ── HISTORY TAGS ─────────────────────────────────
    {"name": "ancient-india",         "category": "topic",   "display_name": "Ancient India",           "upsc_importance": 7},
    {"name": "medieval-india",        "category": "topic",   "display_name": "Medieval India",          "upsc_importance": 7},
    {"name": "modern-india",          "category": "topic",   "display_name": "Modern India",            "upsc_importance": 9},
    {"name": "freedom-struggle",      "category": "topic",   "display_name": "Freedom Struggle",        "upsc_importance": 9},
    {"name": "post-independence",     "category": "topic",   "display_name": "Post Independence",       "upsc_importance": 8},
    {"name": "art-culture",           "category": "topic",   "display_name": "Art and Culture",         "upsc_importance": 8},
    {"name": "world-history",         "category": "topic",   "display_name": "World History",           "upsc_importance": 7},

    # ── GEOGRAPHY TAGS ────────────────────────────────
    {"name": "physical-geography",    "category": "topic",   "display_name": "Physical Geography",      "upsc_importance": 9},
    {"name": "indian-geography",      "category": "topic",   "display_name": "Indian Geography",        "upsc_importance": 9},
    {"name": "world-geography",       "category": "topic",   "display_name": "World Geography",         "upsc_importance": 7},
    {"name": "monsoon",               "category": "topic",   "display_name": "Monsoon",                 "upsc_importance": 9},
    {"name": "climate-change",        "category": "theme",   "display_name": "Climate Change",          "upsc_importance": 9},
    {"name": "rivers",                "category": "topic",   "display_name": "Rivers of India",         "upsc_importance": 8},
    {"name": "agriculture",           "category": "topic",   "display_name": "Agriculture",             "upsc_importance": 8},
    {"name": "disasters",             "category": "topic",   "display_name": "Disaster Management",     "upsc_importance": 8},
    {"name": "environment",           "category": "topic",   "display_name": "Environment",             "upsc_importance": 9},
    {"name": "biodiversity",          "category": "topic",   "display_name": "Biodiversity",            "upsc_importance": 8},
    {"name": "el-nino",               "category": "topic",   "display_name": "El Nino",                 "upsc_importance": 8},

    # ── POLITY TAGS ───────────────────────────────────
    {"name": "constitution",          "category": "topic",   "display_name": "Constitution",            "upsc_importance": 10},
    {"name": "fundamental-rights",    "category": "topic",   "display_name": "Fundamental Rights",      "upsc_importance": 10},
    {"name": "dpsp",                  "category": "topic",   "display_name": "DPSP",                    "upsc_importance": 9},
    {"name": "parliament",            "category": "topic",   "display_name": "Parliament",              "upsc_importance": 9},
    {"name": "judiciary",             "category": "topic",   "display_name": "Judiciary",               "upsc_importance": 9},
    {"name": "federalism",            "category": "topic",   "display_name": "Federalism",              "upsc_importance": 9},
    {"name": "local-governance",      "category": "topic",   "display_name": "Local Governance",        "upsc_importance": 8},
    {"name": "elections",             "category": "topic",   "display_name": "Elections",               "upsc_importance": 8},
    {"name": "constitutional-bodies", "category": "topic",   "display_name": "Constitutional Bodies",   "upsc_importance": 9},
    {"name": "governance",            "category": "theme",   "display_name": "Governance",              "upsc_importance": 9},

    # ── ECONOMY TAGS ──────────────────────────────────
    {"name": "indian-economy",        "category": "topic",   "display_name": "Indian Economy",          "upsc_importance": 9},
    {"name": "gdp-growth",            "category": "topic",   "display_name": "GDP and Growth",          "upsc_importance": 8},
    {"name": "inflation",             "category": "topic",   "display_name": "Inflation",               "upsc_importance": 8},
    {"name": "banking",               "category": "topic",   "display_name": "Banking System",          "upsc_importance": 8},
    {"name": "rbi",                   "category": "entity",  "display_name": "RBI",                     "upsc_importance": 9},
    {"name": "fiscal-policy",         "category": "topic",   "display_name": "Fiscal Policy",           "upsc_importance": 8},
    {"name": "monetary-policy",       "category": "topic",   "display_name": "Monetary Policy",         "upsc_importance": 8},
    {"name": "budget",                "category": "topic",   "display_name": "Union Budget",            "upsc_importance": 9},
    {"name": "trade",                 "category": "topic",   "display_name": "Trade and Commerce",      "upsc_importance": 7},
    {"name": "poverty",               "category": "topic",   "display_name": "Poverty and Development", "upsc_importance": 9},
    {"name": "schemes",               "category": "topic",   "display_name": "Government Schemes",      "upsc_importance": 9},

    # ── SCIENCE AND TECH TAGS ─────────────────────────
    {"name": "space",                 "category": "topic",   "display_name": "Space Technology",        "upsc_importance": 8},
    {"name": "defence-tech",          "category": "topic",   "display_name": "Defence Technology",      "upsc_importance": 7},
    {"name": "biotech",               "category": "topic",   "display_name": "Biotechnology",           "upsc_importance": 7},
    {"name": "it-cyber",              "category": "topic",   "display_name": "IT and Cyber Security",   "upsc_importance": 8},
    {"name": "nuclear",               "category": "topic",   "display_name": "Nuclear Technology",      "upsc_importance": 7},
    {"name": "isro",                  "category": "entity",  "display_name": "ISRO",                    "upsc_importance": 9},
    {"name": "ai-ml",                 "category": "topic",   "display_name": "Artificial Intelligence", "upsc_importance": 8},

    # ── INTERNATIONAL RELATIONS TAGS ──────────────────
    {"name": "india-usa",             "category": "topic",   "display_name": "India USA Relations",     "upsc_importance": 8},
    {"name": "india-china",           "category": "topic",   "display_name": "India China Relations",   "upsc_importance": 9},
    {"name": "india-pakistan",        "category": "topic",   "display_name": "India Pakistan",          "upsc_importance": 8},
    {"name": "saarc",                 "category": "entity",  "display_name": "SAARC",                   "upsc_importance": 7},
    {"name": "un",                    "category": "entity",  "display_name": "United Nations",          "upsc_importance": 8},
    {"name": "g20",                   "category": "entity",  "display_name": "G20",                     "upsc_importance": 9},
    {"name": "brics",                 "category": "entity",  "display_name": "BRICS",                   "upsc_importance": 8},
    {"name": "foreign-policy",        "category": "topic",   "display_name": "Foreign Policy",          "upsc_importance": 9},

    # ── SOCIAL ISSUES TAGS ────────────────────────────
    {"name": "education",             "category": "topic",   "display_name": "Education",               "upsc_importance": 8},
    {"name": "health",                "category": "topic",   "display_name": "Health",                  "upsc_importance": 8},
    {"name": "women-empowerment",     "category": "topic",   "display_name": "Women Empowerment",       "upsc_importance": 9},
    {"name": "tribals",               "category": "topic",   "display_name": "Tribal Issues",           "upsc_importance": 8},
    {"name": "urbanisation",          "category": "topic",   "display_name": "Urbanisation",            "upsc_importance": 7},
    {"name": "communalism",           "category": "topic",   "display_name": "Communalism",             "upsc_importance": 8},
    {"name": "social-justice",        "category": "theme",   "display_name": "Social Justice",          "upsc_importance": 9},

    # ── ETHICS TAGS ───────────────────────────────────
    {"name": "ethics-integrity",      "category": "topic",   "display_name": "Ethics and Integrity",    "upsc_importance": 10},
    {"name": "aptitude",              "category": "topic",   "display_name": "Aptitude",                "upsc_importance": 9},
    {"name": "emotional-intelligence","category": "topic",   "display_name": "Emotional Intelligence",  "upsc_importance": 8},
    {"name": "civil-services",        "category": "topic",   "display_name": "Civil Services Values",   "upsc_importance": 10},
    {"name": "case-studies",          "category": "topic",   "display_name": "Case Studies",            "upsc_importance": 9},

    # ── SYLLABUS TAGS ─────────────────────────────────
    {"name": "gs1",                   "category": "syllabus","display_name": "GS Paper 1",              "upsc_importance": 10},
    {"name": "gs2",                   "category": "syllabus","display_name": "GS Paper 2",              "upsc_importance": 10},
    {"name": "gs3",                   "category": "syllabus","display_name": "GS Paper 3",              "upsc_importance": 10},
    {"name": "gs4",                   "category": "syllabus","display_name": "GS Paper 4",              "upsc_importance": 10},
    {"name": "prelims-gs1",           "category": "syllabus","display_name": "Prelims GS1",             "upsc_importance": 10},
    {"name": "prelims-csat",          "category": "syllabus","display_name": "Prelims CSAT",            "upsc_importance": 10},
    {"name": "essay-paper",           "category": "syllabus","display_name": "Essay Paper",             "upsc_importance": 9},
]

async def seed_tags():
    async with AsyncSessionLocal() as db:
        inserted = 0
        skipped  = 0
        for tag_data in TAGS:
            result = await db.execute(select(Tag).where(Tag.name == tag_data["name"]))
            existing = result.scalar_one_or_none()
            if existing:
                skipped += 1
                continue
            tag = Tag(
                name            = tag_data["name"],
                category        = tag_data["category"],
                display_name    = tag_data["display_name"],
                upsc_importance = tag_data.get("upsc_importance", 5),
            )
            db.add(tag)
            inserted += 1
        await db.commit()
        print(f"Tags seeded: {inserted} inserted, {skipped} skipped")

if __name__ == "__main__":
    asyncio.run(seed_tags())