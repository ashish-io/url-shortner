from ..models.user import User, UserCreate
from ..repository.user import get_user_by_email, get_user_by_username, add_user
from ..utilities.password import hash_password, verify_password
from ..exception import EmailAlereadyExists, UsernameAlreadyExists, InvalidCredentials
from ..utilities.token_creation import create_token
from sqlmodel import Session

def registration(user: UserCreate, session: Session):
  existing_username = get_user_by_username(user.username, session=session)
  if existing_username is not None:
      raise UsernameAlreadyExists()

  existing_email = get_user_by_email(user.email, session=session)

  if existing_email is not None:
    raise EmailAlereadyExists()
  

  new_user = User(
    username= user.username,
    email=user.email,
    hashed_password=hash_password(user.password)
  )
  add_user(new_user, session=session)
  session.commit()
  session.refresh(new_user)

  return new_user

def authentication(username, password, session: Session):
  

  

  user = get_user_by_username(username=username, session=session)


  if user is None:
    raise InvalidCredentials()
  
  if not verify_password(plain_password=password, hashed_password=user.hashed_password):
    raise InvalidCredentials()

  token = create_token(username)

  return token

  









