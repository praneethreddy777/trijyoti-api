import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import select
from app.models.content import Syllabus
from scripts.db_session import AsyncSessionLocal

PRELIMS_GS1 = [
    ("prelims","GS1","History","History of India","Art and Culture of India", True),
    ("prelims","GS1","History","History of India","Ancient Indian History", False),
    ("prelims","GS1","History","History of India","Medieval Indian History", False),
    ("prelims","GS1","History","History of India","Modern Indian History from 1757 to 1947", True),
    ("prelims","GS1","History","History of India","Important personalities of Freedom Struggle", True),
    ("prelims","GS1","History","History of India","Post Independence Consolidation", True),
    ("prelims","GS1","History","World History","Industrial Revolution", False),
    ("prelims","GS1","History","World History","World Wars", True),
    ("prelims","GS1","History","World History","Redrawal of national boundaries", False),
    ("prelims","GS1","History","World History","Colonization and Decolonization", False),
    ("prelims","GS1","History","World History","Cold War", True),
    ("prelims","GS1","Geography","Indian Geography","Physical Features of India", True),
    ("prelims","GS1","Geography","Indian Geography","Drainage System of India", True),
    ("prelims","GS1","Geography","Indian Geography","Climate of India", True),
    ("prelims","GS1","Geography","Indian Geography","Natural Vegetation and Wildlife", True),
    ("prelims","GS1","Geography","Indian Geography","Agriculture in India", True),
    ("prelims","GS1","Geography","Indian Geography","Minerals and Industries", False),
    ("prelims","GS1","Geography","Indian Geography","Transport and Communication", False),
    ("prelims","GS1","Geography","World Geography","Physical Geography of World", True),
    ("prelims","GS1","Geography","World Geography","World Geopolitics", True),
    ("prelims","GS1","Polity","Indian Polity","Indian Constitution", True),
    ("prelims","GS1","Polity","Indian Polity","Fundamental Rights", True),
    ("prelims","GS1","Polity","Indian Polity","Directive Principles of State Policy", True),
    ("prelims","GS1","Polity","Indian Polity","Fundamental Duties", False),
    ("prelims","GS1","Polity","Indian Polity","Union Executive", True),
    ("prelims","GS1","Polity","Indian Polity","Parliament", True),
    ("prelims","GS1","Polity","Indian Polity","State Executive and Legislature", True),
    ("prelims","GS1","Polity","Indian Polity","Judiciary", True),
    ("prelims","GS1","Polity","Indian Polity","Federalism", True),
    ("prelims","GS1","Polity","Indian Polity","Constitutional Bodies", True),
    ("prelims","GS1","Polity","Indian Polity","Non-Constitutional Bodies", True),
    ("prelims","GS1","Polity","Indian Polity","Local Self Government", True),
    ("prelims","GS1","Polity","Indian Polity","Elections", True),
    ("prelims","GS1","Economy","Indian Economy","Planning and Economic Development", True),
    ("prelims","GS1","Economy","Indian Economy","Agriculture and Food Management", True),
    ("prelims","GS1","Economy","Indian Economy","Industry and Services", False),
    ("prelims","GS1","Economy","Indian Economy","Inclusive Growth", True),
    ("prelims","GS1","Economy","Indian Economy","Banking and Financial Sector", True),
    ("prelims","GS1","Economy","Indian Economy","Monetary and Fiscal Policy", True),
    ("prelims","GS1","Economy","Indian Economy","Government Budgeting", True),
    ("prelims","GS1","Economy","Indian Economy","Infrastructure", False),
    ("prelims","GS1","Economy","Indian Economy","Investment Models", False),
    ("prelims","GS1","Environment","Environment and Ecology","Biodiversity", True),
    ("prelims","GS1","Environment","Environment and Ecology","Climate Change", True),
    ("prelims","GS1","Environment","Environment and Ecology","Environmental Impact Assessment", True),
    ("prelims","GS1","Environment","Environment and Ecology","Conservation", True),
    ("prelims","GS1","Environment","Environment and Ecology","Pollution", True),
    ("prelims","GS1","Environment","Environment and Ecology","International Environmental Treaties", True),
    ("prelims","GS1","Science","Science and Technology","Developments in Science and Technology", True),
    ("prelims","GS1","Science","Science and Technology","Space Technology", True),
    ("prelims","GS1","Science","Science and Technology","Biotechnology", True),
    ("prelims","GS1","Science","Science and Technology","Defence Technology", False),
    ("prelims","GS1","Science","Science and Technology","IT and Computers", True),
    ("prelims","GS1","Science","Science and Technology","Indigenization of Technology", False),
    ("prelims","GS1","Current Affairs","Current Events","National Current Affairs", True),
    ("prelims","GS1","Current Affairs","Current Events","International Current Affairs", True),
    ("prelims","GS1","Current Affairs","Current Events","Sports", False),
    ("prelims","GS1","Current Affairs","Current Events","Awards and Honours", False),
]

PRELIMS_CSAT = [
    ("prelims","CSAT","CSAT","Comprehension","Reading Comprehension", True),
    ("prelims","CSAT","CSAT","Comprehension","Passage Analysis", True),
    ("prelims","CSAT","CSAT","Reasoning","Logical Reasoning", True),
    ("prelims","CSAT","CSAT","Reasoning","Analytical Ability", True),
    ("prelims","CSAT","CSAT","Reasoning","Decision Making", True),
    ("prelims","CSAT","CSAT","Mental Ability","General Mental Ability", True),
    ("prelims","CSAT","CSAT","Mental Ability","Basic Numeracy", True),
    ("prelims","CSAT","CSAT","Mental Ability","Data Interpretation", True),
    ("prelims","CSAT","CSAT","Communication","Interpersonal Skills", False),
    ("prelims","CSAT","CSAT","English","English Language Comprehension", True),
]

MAINS_GS1 = [
    ("mains","GS1","History","Indian Heritage and Culture","Art Forms, Literature and Architecture", True),
    ("mains","GS1","History","Indian Heritage and Culture","Ancient to Modern History", True),
    ("mains","GS1","History","Modern Indian History","Events from 1857 to Independence", True),
    ("mains","GS1","History","Modern Indian History","Freedom Struggle — Various stages and leaders", True),
    ("mains","GS1","History","Post Independence","Reorganisation of States", False),
    ("mains","GS1","History","Post Independence","Nehru to Modi era policies", True),
    ("mains","GS1","History","World History","Industrial Revolution and effects", True),
    ("mains","GS1","History","World History","World Wars and geopolitical changes", True),
    ("mains","GS1","History","World History","Colonization and Cold War", True),
    ("mains","GS1","Geography","Indian Society","Salient features of Indian society", True),
    ("mains","GS1","Geography","Indian Society","Diversity of India", True),
    ("mains","GS1","Geography","Indian Society","Role of Women", True),
    ("mains","GS1","Geography","Indian Society","Poverty and Developmental issues", True),
    ("mains","GS1","Geography","Indian Society","Urbanisation and related issues", True),
    ("mains","GS1","Geography","Indian Society","Globalisation and effects", True),
    ("mains","GS1","Geography","World Geography","Physical Geography", True),
    ("mains","GS1","Geography","World Geography","Distribution of resources globally", True),
    ("mains","GS1","Geography","World Geography","Natural hazards and disasters", True),
]

MAINS_GS2 = [
    ("mains","GS2","Polity","Indian Constitution","Features, amendments, significant provisions", True),
    ("mains","GS2","Polity","Indian Constitution","Comparison with world constitutions", False),
    ("mains","GS2","Polity","Governance","Functions and responsibilities of Union and States", True),
    ("mains","GS2","Polity","Governance","Separation of powers", True),
    ("mains","GS2","Polity","Governance","Dispute redressal mechanisms", True),
    ("mains","GS2","Polity","Governance","Alternative dispute redressal", False),
    ("mains","GS2","Polity","Legislature","Parliament and State Legislatures", True),
    ("mains","GS2","Polity","Legislature","Structure, functioning, conduct of business", True),
    ("mains","GS2","Polity","Judiciary","Structure, organisation and functioning", True),
    ("mains","GS2","Polity","Judiciary","Appointment and transfer of judges", True),
    ("mains","GS2","Polity","Local Government","Devolution of powers", True),
    ("mains","GS2","Polity","Local Government","73rd and 74th Constitutional Amendments", True),
    ("mains","GS2","Polity","Constitutional Bodies","UPSC, Election Commission, CAG", True),
    ("mains","GS2","Polity","Constitutional Bodies","Finance Commission, National Commissions", True),
    ("mains","GS2","Governance","Government Policies","Government policies and interventions", True),
    ("mains","GS2","Governance","Government Policies","Design and implementation issues", True),
    ("mains","GS2","Governance","Welfare Schemes","Welfare schemes for vulnerable sections", True),
    ("mains","GS2","Governance","Welfare Schemes","Performance of mechanisms", True),
    ("mains","GS2","Governance","E-Governance","Applications, models, successes, limitations", True),
    ("mains","GS2","Governance","Transparency","Important aspects of governance", True),
    ("mains","GS2","International","International Relations","India and its neighbourhood", True),
    ("mains","GS2","International","International Relations","Bilateral, regional and global groupings", True),
    ("mains","GS2","International","International Relations","Effect of policies of developed countries on India", True),
    ("mains","GS2","International","International Organizations","Important International Institutions", True),
    ("mains","GS2","International","International Organizations","UN and its agencies", True),
]

MAINS_GS3 = [
    ("mains","GS3","Economy","Economic Development","Indian Economy and planning", True),
    ("mains","GS3","Economy","Economic Development","Government Budgeting", True),
    ("mains","GS3","Economy","Agriculture","Issues of food security", True),
    ("mains","GS3","Economy","Agriculture","Direct and indirect farm subsidies", True),
    ("mains","GS3","Economy","Agriculture","Minimum Support Price", True),
    ("mains","GS3","Economy","Agriculture","Technology missions", True),
    ("mains","GS3","Economy","Industry","Industrial policy and licensing", True),
    ("mains","GS3","Economy","Industry","Infrastructure — Energy, Ports, Roads", True),
    ("mains","GS3","Economy","Investment","FDI and FII policies", True),
    ("mains","GS3","Economy","Investment","Economic effects of liberalisation", True),
    ("mains","GS3","Science","Science and Technology","Role in development", True),
    ("mains","GS3","Science","Science and Technology","Achievements of Indians in S&T", True),
    ("mains","GS3","Science","Science and Technology","Space and Defence", True),
    ("mains","GS3","Environment","Environment","Conservation, Environmental Pollution", True),
    ("mains","GS3","Environment","Environment","Environmental Impact Assessment", True),
    ("mains","GS3","Environment","Climate Change","Climate change and its effects", True),
    ("mains","GS3","Environment","Climate Change","International agreements — Paris, UNFCCC", True),
    ("mains","GS3","Security","Internal Security","Role of external state and non-state actors", True),
    ("mains","GS3","Security","Internal Security","Challenges to internal security", True),
    ("mains","GS3","Security","Internal Security","Money laundering and prevention", True),
    ("mains","GS3","Security","Disaster Management","Disaster and disaster management", True),
    ("mains","GS3","Security","Disaster Management","Linkages between development and spread of extremism", True),
]

MAINS_GS4 = [
    ("mains","GS4","Ethics","Ethics and Human Interface","Essence, determinants and consequences", True),
    ("mains","GS4","Ethics","Ethics and Human Interface","Ethics in private and public relationships", True),
    ("mains","GS4","Ethics","Attitude","Content, structure, function", True),
    ("mains","GS4","Ethics","Attitude","Its influence on thought and behaviour", True),
    ("mains","GS4","Ethics","Aptitude","Aptitude and foundational values for civil services", True),
    ("mains","GS4","Ethics","Aptitude","Integrity, impartiality and non-partisanship", True),
    ("mains","GS4","Ethics","Emotional Intelligence","Utilities and application in administration", True),
    ("mains","GS4","Ethics","Moral Thinkers","Contributions of moral thinkers — India and world", True),
    ("mains","GS4","Ethics","Public Service","Public service values and ethics in administration", True),
    ("mains","GS4","Ethics","Public Service","Status and problems", True),
    ("mains","GS4","Ethics","Probity","Probity in Governance", True),
    ("mains","GS4","Ethics","Probity","Information sharing and transparency in government", True),
    ("mains","GS4","Ethics","Case Studies","Case Studies on ethical issues", True),
]

MAINS_ESSAY = [
    ("mains","Essay","Essay","Philosophical","Abstract philosophical themes", True),
    ("mains","Essay","Essay","Social Issues","Gender, education, poverty themes", True),
    ("mains","Essay","Essay","Economy","Economic development and policy themes", True),
    ("mains","Essay","Essay","Governance","Democracy, governance themes", True),
    ("mains","Essay","Essay","International","Global issues and India's role", True),
    ("mains","Essay","Essay","Science and Tech","Technology and society themes", True),
    ("mains","Essay","Essay","Environment","Environmental themes", True),
    ("mains","Essay","Essay","Ethics","Values, integrity, character themes", True),
]

OPTIONAL_GEOGRAPHY = [
    ("optional","Geography Optional","Geography","Physical Geography","Geomorphology", True),
    ("optional","Geography Optional","Geography","Physical Geography","Climatology", True),
    ("optional","Geography Optional","Geography","Physical Geography","Oceanography", False),
    ("optional","Geography Optional","Geography","Physical Geography","Biogeography", False),
    ("optional","Geography Optional","Geography","Human Geography","Population Geography", True),
    ("optional","Geography Optional","Geography","Human Geography","Settlement Geography", True),
    ("optional","Geography Optional","Geography","Human Geography","Economic Geography", True),
    ("optional","Geography Optional","Geography","Indian Geography","Physiography of India", True),
    ("optional","Geography Optional","Geography","Indian Geography","Climate of India", True),
    ("optional","Geography Optional","Geography","Indian Geography","Agriculture of India", True),
    ("optional","Geography Optional","Geography","Indian Geography","Industries of India", True),
    ("optional","Geography Optional","Geography","Indian Geography","Transport of India", True),
]

OPTIONAL_HISTORY = [
    ("optional","History Optional","History","Ancient India","Sources of Ancient History", False),
    ("optional","History Optional","History","Ancient India","Indus Valley Civilization", True),
    ("optional","History Optional","History","Ancient India","Vedic Age", True),
    ("optional","History Optional","History","Ancient India","Buddhism and Jainism", True),
    ("optional","History Optional","History","Ancient India","Mauryan Empire", True),
    ("optional","History Optional","History","Ancient India","Gupta Empire", True),
    ("optional","History Optional","History","Medieval India","Delhi Sultanate", True),
    ("optional","History Optional","History","Medieval India","Mughal Empire", True),
    ("optional","History Optional","History","Medieval India","Bhakti and Sufi Movements", True),
    ("optional","History Optional","History","Modern India","British Expansion", True),
    ("optional","History Optional","History","Modern India","Economic Impact of British Rule", True),
    ("optional","History Optional","History","Modern India","Social and Religious Reform Movements", True),
    ("optional","History Optional","History","Modern India","National Movement", True),
]

OPTIONAL_POLITY = [
    ("optional","PSIR Optional","PSIR","Political Theory","State, Sovereignty, Power", True),
    ("optional","PSIR Optional","PSIR","Political Theory","Democracy, Rights, Justice", True),
    ("optional","PSIR Optional","PSIR","Indian Government","Constitution and Government", True),
    ("optional","PSIR Optional","PSIR","Indian Government","Political Parties", True),
    ("optional","PSIR Optional","PSIR","Indian Government","Pressure Groups", False),
    ("optional","PSIR Optional","PSIR","International Relations","UN System", True),
    ("optional","PSIR Optional","PSIR","International Relations","Cold War and Post Cold War", True),
    ("optional","PSIR Optional","PSIR","International Relations","India's Foreign Policy", True),
]

OPTIONAL_PUBLIC_ADMIN = [
    ("optional","Public Administration Optional","Public Admin","Administrative Theory","Introduction to Administrative Theory", True),
    ("optional","Public Administration Optional","Public Admin","Administrative Theory","Theories of Organisation", True),
    ("optional","Public Administration Optional","Public Admin","Administrative Theory","Accountability and Control", True),
    ("optional","Public Administration Optional","Public Admin","Indian Administration","Evolution of Indian Administration", True),
    ("optional","Public Administration Optional","Public Admin","Indian Administration","Union Government", True),
    ("optional","Public Administration Optional","Public Admin","Indian Administration","State Administration", True),
    ("optional","Public Administration Optional","Public Admin","Indian Administration","District Administration", True),
    ("optional","Public Administration Optional","Public Admin","Development Dynamics","Development Administration", True),
    ("optional","Public Administration Optional","Public Admin","Development Dynamics","New Public Administration", True),
]

OPTIONAL_ANTHROPOLOGY = [
    ("optional","Anthropology Optional","Anthropology","Physical Anthropology","Evolution of Man", True),
    ("optional","Anthropology Optional","Anthropology","Physical Anthropology","Genetics", True),
    ("optional","Anthropology Optional","Anthropology","Social Anthropology","Social Structure", True),
    ("optional","Anthropology Optional","Anthropology","Social Anthropology","Marriage Family and Kinship", True),
    ("optional","Anthropology Optional","Anthropology","Indian Anthropology","Tribal Situation in India", True),
    ("optional","Anthropology Optional","Anthropology","Indian Anthropology","Scheduled Tribes", True),
    ("optional","Anthropology Optional","Anthropology","Applied Anthropology","Role of Anthropology", False),
]

ALL_SYLLABUS = (
    PRELIMS_GS1 + PRELIMS_CSAT +
    MAINS_GS1 + MAINS_GS2 + MAINS_GS3 + MAINS_GS4 + MAINS_ESSAY +
    OPTIONAL_GEOGRAPHY + OPTIONAL_HISTORY + OPTIONAL_POLITY +
    OPTIONAL_PUBLIC_ADMIN + OPTIONAL_ANTHROPOLOGY
)

async def seed_syllabus():
    async with AsyncSessionLocal() as db:
        inserted = 0
        skipped  = 0
        for item in ALL_SYLLABUS:
            exam_type, paper, subject, topic, subtopic, high_wt = item
            result = await db.execute(
                select(Syllabus).where(
                    Syllabus.exam_type == exam_type,
                    Syllabus.paper     == paper,
                    Syllabus.subject   == subject,
                    Syllabus.topic     == topic,
                    Syllabus.subtopic  == subtopic,
                )
            )
            existing = result.scalar_one_or_none()
            if existing:
                skipped += 1
                continue
            syllabus_item = Syllabus(
                exam_type         = exam_type,
                paper             = paper,
                subject           = subject,
                topic             = topic,
                subtopic          = subtopic,
                is_high_weightage = high_wt,
            )
            db.add(syllabus_item)
            inserted += 1
        await db.commit()
        print(f"Syllabus seeded: {inserted} inserted, {skipped} skipped")

if __name__ == "__main__":
    asyncio.run(seed_syllabus())