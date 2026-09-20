from ..models.user import User, UserView
from ..models.link import LinkView, Link
from ..core.database import get_session
from ..utilities.token_creation import verify_token
from ..core.config import settings


from fastapi import APIRouter,Depends, HTTPException
from sqlmodel import select, Session

router = APIRouter()


@router.get("/user/mylinks", response_model=list[LinkView])
def get_mine_links(session: Session = Depends(get_session), current_user: User = Depends(verify_token)):

    user_id = current_user.id

    links = session.exec(select(Link).where(Link.created_by == user_id)).all()

    link_views = [
        LinkView(
            long_url=link.long_url,
            short_url=f"{settings.base_url}/{link.short_code}",
            created_at=link.created_at,
        )
        for link in links
    ]

    return link_views

   