from ..models.user import UserView, UserCreate
from ..core.database import get_session
from ..services.user_service import registration, authentication
from ..exception import UsernameAlreadyExists, EmailAlereadyExists
from fastapi.security import OAuth2PasswordRequestForm
from ..exception import InvalidCredentials


from fastapi import APIRouter,Depends, HTTPException
from sqlmodel import Session

router = APIRouter()

@router.post("/register", response_model=UserView,status_code=201)
def register(user: UserCreate, session: Session = Depends(get_session)):
    try:
        new_user = registration(user=user, session=session)
    except UsernameAlreadyExists:
        raise HTTPException(status_code=409, detail="Username Already exist")
    except EmailAlereadyExists:
        raise HTTPException(status_code=409, detail="Email already exist")

    return new_user

@router.post("/login")
def login(form: OAuth2PasswordRequestForm = Depends(), session: Session = Depends(get_session)):
  
  try:
      token = authentication(username=form.username, password=form.password, session=session) 

  except InvalidCredentials:
      raise HTTPException(status_code=401, detail="Username or Password is wrong")

  return {"access_token": token, "token_type": "bearer"}
      

  


  

  


