import os
from collections.abc import AsyncGenerator

os.environ['DATABASE_URL'] = f'postgresql+asyncpg://test_user:test_password@localhost:5432/app_annunci_test'
os.environ['JWT_SECRET_KEY'] = 'test_secret_key_12981317239163198317292'

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy import NullPool

from database import Base, get_db
from main import app
from models import annuncio_models as models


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


@pytest.fixture
async def add_annuncio_metadata(db_session: AsyncGenerator[AsyncSession]) -> dict[str, int]:

  test_val = 'test'
  codice_lingua = models.CodiceLingua(codice=test_val)
  categoria = models.Categoria(categoria=test_val)
  tipo_contratto = models.TipoContratto(tipo=test_val)
  monte_ore = models.MonteOre(monte_ore=test_val)
  codice_valuta = models.CodiceValuta(codice=test_val)
  unita_erogazione_salario = models.UnitaErogazioneSalario(unita=test_val)
  regione = models.Regione(regione=test_val)
  formazione = models.Formazione(titolo=test_val)

  db_session.add_all([codice_lingua, categoria, tipo_contratto, monte_ore, codice_valuta, unita_erogazione_salario, regione, formazione])
  await db_session.flush()

  sub_categoria = models.SubCategoria(sub_categoria=test_val, categorie_id=categoria.id)
  citta = models.Citta(citta=test_val, regione_id=regione.id)

  db_session.add_all([sub_categoria, citta])
  await db_session.flush()

  return {
    "codice_lingua_id": codice_lingua.id,
    "categoria_id": categoria.id,
    "sub_categoria_id": sub_categoria.id,
    "tipo_contratto_id": tipo_contratto.id,
    "monte_ore_id": monte_ore.id,
    "codice_valuta_id": codice_valuta.id,
    "unita_erogazione_salario_id": unita_erogazione_salario.id,
    "regione_id": regione.id,
    "citta_id": citta.id,
    "formazione_id": formazione.id
  }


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


def make_auth_header(token: str) -> dict[str, str]:
  return {"Authorization": f"Bearer {token}"}