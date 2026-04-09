from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID

class SyllabusItemResponse(BaseModel):
    id                : int  # Changed from UUID to int to match our DB model
    exam_type         : str
    paper             : Optional[str]
    subject           : Optional[str]
    topic             : str
    subtopic          : Optional[str]
    is_high_weightage : bool
    # upsc_official_text: Optional[str] # Commented out as it's not in our DB model right now

    class Config:
        from_attributes = True

class SyllabusGroupResponse(BaseModel):
    subject  : str
    topics   : List[SyllabusItemResponse]

class TagResponse(BaseModel):
    id              : int
    name            : str
    category        : str
    display_name    : Optional[str]
    upsc_importance : int

    class Config:
        from_attributes = True

class TopicResponse(BaseModel):
    id                : int
    subject           : str
    topic             : str
    subtopic          : Optional[str]
    level             : int
    display_name      : str
    gs_papers         : Optional[List[str]]
    exam_relevance    : Optional[List[str]]
    is_high_weightage : bool
    tags              : List[TagResponse] = []

    class Config:
        from_attributes = True

class SubjectTopicsResponse(BaseModel):
    subject  : str
    topics   : List[TopicResponse]

class TopicTreeNode(BaseModel):
    id                : int
    display_name      : str
    topic             : str
    subtopic          : Optional[str]
    level             : int
    is_high_weightage : bool
    gs_papers         : Optional[List[str]]
    children          : List["TopicTreeNode"] = []
    tags              : List[TagResponse] = []

    class Config:
        from_attributes = True

TopicTreeNode.model_rebuild()