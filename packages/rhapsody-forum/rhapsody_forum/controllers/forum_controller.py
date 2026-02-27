"""Forum controller template."""

from fastapi import APIRouter, HTTPException

from ..schemas import ForumCreate, ForumResponse

router = APIRouter(prefix="/forums", tags=["forums"])


@router.post("/", response_model=ForumResponse)
async def create_forum(_: ForumCreate) -> ForumResponse:
    """Create a forum (template endpoint)."""
    raise HTTPException(status_code=501, detail="Not implemented")


@router.get("/{forum_id}", response_model=ForumResponse)
async def get_forum(_: int) -> ForumResponse:
    """Fetch a forum by ID (template endpoint)."""
    raise HTTPException(status_code=501, detail="Not implemented")
