"""Topic controller template."""

from fastapi import APIRouter, HTTPException

from ..schemas import TopicCreate, TopicResponse

router = APIRouter(prefix="/topics", tags=["topics"])


@router.post("/", response_model=TopicResponse)
async def create_topic(_: TopicCreate) -> TopicResponse:
    """Create a topic (template endpoint)."""
    raise HTTPException(status_code=501, detail="Not implemented")


@router.get("/{topic_id}", response_model=TopicResponse)
async def get_topic(_: int) -> TopicResponse:
    """Fetch a topic by ID (template endpoint)."""
    raise HTTPException(status_code=501, detail="Not implemented")
