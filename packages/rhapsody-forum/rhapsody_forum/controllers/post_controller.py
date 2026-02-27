"""Post controller template."""

from fastapi import APIRouter, HTTPException

from ..schemas import PostCreate, PostResponse

router = APIRouter(prefix="/posts", tags=["posts"])


@router.post("/", response_model=PostResponse)
async def create_post(_: PostCreate) -> PostResponse:
    """Create a post (template endpoint)."""
    raise HTTPException(status_code=501, detail="Not implemented")


@router.get("/{post_id}", response_model=PostResponse)
async def get_post(_: int) -> PostResponse:
    """Fetch a post by ID (template endpoint)."""
    raise HTTPException(status_code=501, detail="Not implemented")
