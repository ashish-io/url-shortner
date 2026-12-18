from pydantic import HttpUrl
from sqlmodel import SQLModel, Field
from datetime import datetime,timezone

from ..core.config import settings

class Link(SQLModel, table = True):
  id: int | None = Field(default = None, primary_key = True)
  long_url : str
  short_code: str = Field(unique = True, index = True)
  created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
  created_by :int = Field(foreign_key = "user.id")

class LinkCreate(SQLModel):
  long_url: HttpUrl
  
class LinkView(SQLModel):
  long_url: str
  short_url: str
  created_at: datetime






