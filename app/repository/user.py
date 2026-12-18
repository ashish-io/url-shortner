from ..core.database import Session
from ..models.user import User

from sqlmodel import select


def add_user(user:User, session:Session):
  session.add(user)
  

def get_user_by_id(user_id:int, session: Session):
  user = session.get(User,user_id)
  return user

def get_user_by_username(username, session: Session):
  user = session.exec(select(User).where(User.username == username)).first()
  return user

def get_user_by_email(email, session: Session):
  user = session.exec(select(User).where(User.email == email)).first()
  return user


