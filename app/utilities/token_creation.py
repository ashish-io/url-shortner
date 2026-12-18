from fastapi.security import OAuth2PasswordBearer
from ..core.config import settings
from ..core.database import get_session
import jwt
from fastapi import HTTPException, Depends
from sqlmodel import Session
from datetime import datetime, timedelta
from ..repository.user import get_user_by_username

ALGORITHM = "HS256"
TOKEN_EXPIRY_TIME = 30

token_extractor = OAuth2PasswordBearer(tokenUrl="/login")

def create_token(username: str):

  payload = {
    "sub": username,
     "exp": datetime.utcnow() + timedelta(minutes = TOKEN_EXPIRY_TIME)
  }

  token = jwt.encode(payload, settings.secret_key, ALGORITHM)

  return token

def verify_token(
    token: str = Depends(token_extractor),
    session: Session = Depends(get_session)
):
    headers = {"WWW-Authenticate": "Bearer"}

    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[ALGORITHM]
        )

    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=401,
            detail="Token expired",
            headers=headers
        )

    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid token",
            headers=headers
        )

    username = payload.get("sub")

    if not username:
        raise HTTPException(
            status_code=401,
            detail="Invalid token",
            headers=headers
        )

    user = get_user_by_username(
        username=username,
        session=session
    )

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid token",
            headers=headers
        )

    return user
  


