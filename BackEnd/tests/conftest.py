import os
from collections.abc import AsyncGenerator

os.environ['DATABASE_URL'] = f'postgresql+asyncpg://test_user:test_password@localhost:5432/app_annunci_test'
os.environ['JWT_SECRET_KEY'] = 'test_secret_key'

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy import NullPool

from database import Base, get_db
from main import app


pytest_plugins = ['anyio']

@pytest.fixture(scope='session')
def anyio_backend():
  return 'asyncio'


@pytest.fixture(scope='session')
def test_engine(): 
  engine = create_async_engine(os.environ['DATABASE_URL'], poolclass=NullPool)
  return engine


@pytest.fixture(scope='session')
async def setup_database(test_engine):
  async with test_engine.begin() as conn:
    await conn.run_sync(Base.metadata.create_all)
  yield

  async with test_engine.begin() as conn:
    await conn.run_sync(Base.metadata.drop_all)

  await test_engine.dispose()


@pytest.fixture #scope = funzione
async def db_session(test_engine, setup_database) -> AsyncGenerator[AsyncSession]:
  conn = await test_engine.connect()
  trans = await conn.begin()

  test_async_session = async_sessionmaker(bind=conn,
                                          class_=AsyncSession,
                                          expire_on_commit=False,
                                          join_transaction_mode='create_savepoint')

  async with test_async_session() as session:
    try:
      yield session
    finally:
      await session.close()
      await trans.rollback()
      await conn.close()


@pytest.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient]:
  async def override_get_db():
    yield db_session

  app.dependency_overrides[get_db] = override_get_db

  async with AsyncClient(transport=ASGITransport(app=app),
                         base_url='http://test') as client:
    yield client

  app.dependency_overrides.clear()


async def create_test_user(client: AsyncClient,
                           email: str = 'test@esempio.com', nome: str = 'NomeTest', cognome: str = 'CognomeTest' , password: str = 'Testpassword'
                           ) -> dict:
  response = await client.post('/api/users',
                               json={"email": email,
                                     "nome": nome,
                                     "cognome": cognome,
                                     "password": password})
  
  assert response.status_code == 201, f'User non creato: {response.text}'
  return response.json()


async def login_user(client: AsyncClient,
                     email: str = 'test@esempio.com',
                     password: str = 'Testpassword'
                     ) -> str:
  response = await client.post('/api/users/login',
                               data={"username": email,
                                     "password": password})

  assert response.status_code == 200, f'Login non riuscito: {response.text}'
  return response.json()['access_token']


def auth_header(token: str) -> dict[str, str]:
  return {"Authorization": f"Bearer {token}"}