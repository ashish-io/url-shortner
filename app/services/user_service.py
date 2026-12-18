from ..models.user import User, UserCreate
from ..repository.user import get_user_by_username, add_user
from ..utilities.password import hash_password, verify_password
from ..exception import EmailAlereadyExists, UsernameAlreadyExists, InvalidCredentials
from ..utilities.token_creation import create_token
from sqlmodel import Session
from sqlalchemy.exc import IntegrityError

def registration(user: UserCreate, session: Session):
  new_user = User(
    username= user.username,
    email=user.email,
    hashed_password=hash_password(user.password)
  )

  try:
    add_user(new_user, session=session)
    session.commit()
  except IntegrityError as error:
    session.rollback()

    # if the collion is of username raise the usernamealreayd exist exceptoin
    if hasattr(error.orig, "diag") and  error.orig.diag.constraint_name == "ix_user_username":
      raise UsernameAlreadyExists()

    # if the collision is of email raise the email alreayd exist exception
    if hasattr(error.orig, "diag") and error.orig.diag.constraint_name == "ix_user_email":
      raise EmailAlereadyExists()

    raise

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
