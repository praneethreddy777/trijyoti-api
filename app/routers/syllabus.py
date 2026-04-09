from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, distinct
from sqlalchemy.orm import selectinload
from typing import List, Optional

from app.core.database import get_db
from app.models.content import Syllabus
from app.models.topic import TopicHierarchy, Tag, TopicTag
from app.schemas.syllabus import (
    SyllabusItemResponse,
    SyllabusGroupResponse,
    TopicResponse,
    TopicTreeNode,
    TagResponse,
)

router = APIRouter(
    prefix="/api/syllabus",
    tags=["Syllabus"]
)

# ── SYLLABUS ENDPOINTS ────────────────────────────────

@router.get("/prelims", summary="Get complete Prelims syllabus (GS1 + CSAT)")
async def get_prelims_syllabus(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Syllabus)
        .where(Syllabus.exam_type == "prelims")
        .order_by(Syllabus.paper, Syllabus.subject, Syllabus.topic, Syllabus.display_order)
    )
    items = result.scalars().all()

    structured = {}
    for item in items:
        paper = item.paper or "General"
        if paper not in structured:
            structured[paper] = {}
        subject = item.subject or "General"
        if subject not in structured[paper]:
            structured[paper][subject] = []
        structured[paper][subject].append(SyllabusItemResponse.model_validate(item))

    return {"exam_type": "prelims", "papers": structured}

@router.get("/mains", summary="Get complete Mains syllabus (GS1 to GS4 + Essay)")
async def get_mains_syllabus(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Syllabus)
        .where(Syllabus.exam_type == "mains")
        .order_by(Syllabus.paper, Syllabus.subject, Syllabus.topic, Syllabus.display_order)
    )
    items = result.scalars().all()

    structured = {}
    for item in items:
        paper = item.paper or "General"
        if paper not in structured:
            structured[paper] = {}
        subject = item.subject or "General"
        if subject not in structured[paper]:
            structured[paper][subject] = []
        structured[paper][subject].append(SyllabusItemResponse.model_validate(item))

    return {"exam_type": "mains", "papers": structured}

@router.get("/optional/list", summary="Get list of all available optional subjects")
async def get_optional_subjects(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(distinct(Syllabus.subject))
        .where(Syllabus.exam_type == "optional")
        .order_by(Syllabus.subject)
    )
    subjects = [row[0] for row in result.fetchall()]
    return {"optional_subjects": subjects}

@router.get("/optional/{subject_name}", summary="Get syllabus for a specific optional subject")
async def get_optional_syllabus(subject_name: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Syllabus)
        .where(
            Syllabus.exam_type == "optional",
            Syllabus.subject.ilike(f"%{subject_name}%")
        )
        .order_by(Syllabus.paper, Syllabus.topic, Syllabus.display_order)
    )
    items = result.scalars().all()

    if not items:
        raise HTTPException(status_code=404, detail=f"No syllabus found for: {subject_name}")

    structured = {}
    for item in items:
        paper = item.paper or "General"
        if paper not in structured:
            structured[paper] = {}
        topic = item.topic or "General"
        if topic not in structured[paper]:
            structured[paper][topic] = []
        structured[paper][topic].append(SyllabusItemResponse.model_validate(item))

    return {"exam_type": "optional", "subject": subject_name, "papers": structured}

@router.get("/high-weightage", summary="Get all high weightage topics across all exams")
async def get_high_weightage(exam_type: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    query = select(Syllabus).where(Syllabus.is_high_weightage == True)
    if exam_type:
        query = query.where(Syllabus.exam_type == exam_type)
    
    query = query.order_by(Syllabus.exam_type, Syllabus.paper, Syllabus.subject, Syllabus.topic)
    result = await db.execute(query)
    items = result.scalars().all()
    
    return {"count": len(items), "topics": [SyllabusItemResponse.model_validate(i) for i in items]}

# ── TOPIC HIERARCHY ENDPOINTS ─────────────────────────

@router.get("/topics", summary="Get all subjects in topic hierarchy")
async def get_all_subjects(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(distinct(TopicHierarchy.subject)).order_by(TopicHierarchy.subject)
    )
    return {"subjects": [row[0] for row in result.fetchall()]}

@router.get("/topics/{subject}", summary="Get all topics for a subject with subtopics")
async def get_subject_topics(subject: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(TopicHierarchy)
        .options(selectinload(TopicHierarchy.tags).selectinload(TopicTag.tag))
        .where(TopicHierarchy.subject.ilike(f"%{subject}%"))
        .order_by(TopicHierarchy.level, TopicHierarchy.display_order, TopicHierarchy.topic)
    )
    nodes = result.scalars().all()

    if not nodes:
        raise HTTPException(status_code=404, detail=f"No topics found for: {subject}")

    tree = {}
    for node in nodes:
        topic_key = node.topic
        if topic_key not in tree:
            tree[topic_key] = {
                "id": node.id,
                "subject": node.subject,
                "topic": node.topic,
                "subtopic": None,
                "level": 2,
                "display_name": node.topic,
                "is_high_weightage": node.is_high_weightage,
                "gs_papers": node.gs_papers,
                "exam_relevance": node.exam_relevance,
                "tags": [],
                "subtopics": []
            }

        if node.subtopic:
            tag_list = [{"id": tt.tag.id, "name": tt.tag.name, "category": tt.tag.category, "display_name": tt.tag.display_name, "upsc_importance": tt.tag.upsc_importance} for tt in node.tags if tt.tag]
            tree[topic_key]["subtopics"].append({
                "id": node.id,
                "topic": node.topic,
                "subtopic": node.subtopic,
                "level": 3,
                "display_name": node.subtopic,
                "is_high_weightage": node.is_high_weightage,
                "gs_papers": node.gs_papers,
                "tags": tag_list,
            })

    return {"subject": subject, "topics": list(tree.values())}

@router.get("/topics/{subject}/{topic}", summary="Get specific topic with all subtopics and tags")
async def get_topic_detail(subject: str, topic: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(TopicHierarchy)
        .options(selectinload(TopicHierarchy.tags).selectinload(TopicTag.tag))
        .where(TopicHierarchy.subject.ilike(f"%{subject}%"), TopicHierarchy.topic.ilike(f"%{topic}%"))
        .order_by(TopicHierarchy.level)
    )
    nodes = result.scalars().all()

    if not nodes:
        raise HTTPException(status_code=404, detail=f"Topic not found: {subject}/{topic}")

    subtopics = []
    all_tags = []

    for node in nodes:
        for tt in node.tags:
            if tt.tag:
                tag_obj = {"id": tt.tag.id, "name": tt.tag.name, "category": tt.tag.category, "display_name": tt.tag.display_name, "upsc_importance": tt.tag.upsc_importance}
                if tag_obj not in all_tags:
                    all_tags.append(tag_obj)

        if node.subtopic:
            subtopics.append({"id": node.id, "subtopic": node.subtopic, "display_name": node.subtopic, "is_high_weightage": node.is_high_weightage, "tags": [tag_obj]})

    return {"subject": subject, "topic": topic, "gs_papers": nodes[0].gs_papers if nodes else [], "all_tags": all_tags, "subtopics": subtopics}