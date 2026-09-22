#import the necessary thing 
import pytest
from sqlmodel import SQLModel, create_engine,Session
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient
from types import SimpleNamespace

from ..core.main import app
from ..core.database import get_session
from ..utilities.token_creation import verify_token

@pytest.fixture(scope="function")
def test_session():

  test_eninge = create_engine(

    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool

  )

  SQLModel.metadata.create_all(test_eninge)

  with Session(test_eninge) as session:
    yield session

  SQLModel.metadata.drop_all(test_eninge)



#get the fake browser request thing 
@pytest.fixture(scope="function")
def test_client(test_session):
  def override_get_session():
    yield test_session

  app.dependency_overrides[get_session] = override_get_session

  yield TestClient(app)

  app.dependency_overrides.clear()

@pytest.fixture(scope="function")
def authenticated_test_client(test_client):
  fake_user = SimpleNamespace(id=1)
  app.dependency_overrides[verify_token] = lambda: fake_user

  yield test_client

  app.dependency_overrides.clear()

  


  



#get the fake authenticated user 

