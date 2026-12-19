from ..models.user import User
from ..models.link import LinkCreate, Link, LinkView
from ..core.database import get_session
from ..services.rate_limiter_serivice import rate_limiter
from ..utilities.token_creation import verify_token
from ..services.link_service import create_short_link, search_short_link, delete_short_link
from ..repository.link import get_all_links_byUserID
from ..core.config import settings
from ..exception import LinkNotFound, OwnerNotMatch, ShortCodeGenerationFailed

from fastapi import APIRouter,Depends,HTTPException
from sqlmodel import Session
from fastapi.responses import RedirectResponse


router = APIRouter()


@router.post("/link/shortern", response_model=Link,status_code=201)
def create_and_store_short_code(
    url: LinkCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(verify_token)
  ):

  try:
    link = create_short_link(
      long_url = str(url.long_url),
      current_user_id = current_user.id,
      session = session)
  except ShortCodeGenerationFailed:
    raise HTTPException(status_code=503, detail="Could not generate a unique short code.")
  
  return link


@router.get("/link/my_links", response_model=list[LinkView])
def my_links(session: Session = Depends(get_session), current_user: User = Depends(verify_token)):
  user_links = get_all_links_byUserID(user_id=current_user.id, session=session)

  link_views = [LinkView(
      long_url= link.long_url,
      short_url=f"{settings.base_url.rstrip('/')}/link/{link.short_code}",
      created_at=link.created_at
  ) for link in user_links]

  return link_views




@router.get("/link/{short_code}")
def redirect_to_long_url(
    short_code: str,
    session: Session = Depends(get_session),
    access : None = Depends(rate_limiter(limit=10, window_seconds=60))
  ):

  try:
    long_url = search_short_link(short_code=short_code, session=session)
    
  except LinkNotFound:
    raise HTTPException(status_code=404, detail= "Link Not Found")

  return RedirectResponse(url=long_url, status_code=302)


  


@router.delete("/link/{short_code}", status_code= 204)
def delete_link(
    short_code: str,
    session: Session = Depends(get_session),
    current_user: User = Depends(verify_token)
  ):

  try:
    delete_short_link(short_code=short_code,user_id = current_user.id,session=session)
  except LinkNotFound:
    raise HTTPException(status_code= 404, detail="Link not found")
  except OwnerNotMatch:
    raise HTTPException(status_code= 403, detail= "Permission denied")
