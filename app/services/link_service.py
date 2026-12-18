from ..utilities.short_code_generation import short_code_generator
from sqlmodel import Session
from ..models.link import Link
from ..repository.link import add_link, get_link, delete_link
from ..cache_service.link import get_cache_url, set_cache, delete_cache
from ..exception import LinkNotFound, OwnerNotMatch, ShortCodeGenerationFailed
from sqlalchemy.exc import IntegrityError


def create_short_link(long_url:str, current_user_id:int, session:Session):
  MAX_ATTEMPTS = 3

  for attempt in range(MAX_ATTEMPTS):
    short_code = short_code_generator()
    link = Link(
      long_url=long_url,
      short_code=short_code,
      created_by=current_user_id
    )

    try:
      add_link(link, session)
      session.commit()
    except IntegrityError as error:
      session.rollback()

      if hasattr(error.orig, "diag") and error.orig.diag.constraint_name == "ix_link_short_code":
        continue
      raise

    session.refresh(link)
    return link

  raise ShortCodeGenerationFailed()


def search_short_link(short_code, session: Session):

  cache_value = get_cache_url(short_code=short_code)

  if cache_value is not None:
    print("HITTING THE CACHE")
    return cache_value

  print("HITTING THE DATABASE") 
  link = get_link(short_code=short_code, session=session)

  if link is None:
    raise LinkNotFound()

  set_cache(short_code=short_code, long_url=link.long_url)
  return link.long_url



def delete_short_link(short_code,user_id, session: Session):
  link = get_link(short_code=short_code, session=session)

  if link is None: 
    raise LinkNotFound()

  if link.created_by != user_id:
    raise OwnerNotMatch()

  delete_link(link=link, session=session)
  session.commit()

  delete_cache(short_code=short_code)


  


 




    


