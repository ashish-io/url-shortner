from sqlmodel import Session
from ..models.link import Link


from sqlmodel import select


def add_link(link:Link, session:Session):
  session.add(link)
  

def get_link(short_code:str, session:Session):
  
    result = session.exec(select(Link).where(Link.short_code == short_code)).first()
  
    return result 

def get_all_links_byUserID(user_id:int, session:Session):
  statement = select(Link).where(Link.created_by == user_id)
  result = session.exec(statement).all()
  return result 

def delete_link(link: Link, session: Session):
   session.delete(link)



