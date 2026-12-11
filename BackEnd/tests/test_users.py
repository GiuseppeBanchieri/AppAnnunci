import pytest
from httpx import AsyncClient

from tests.conftest import make_auth_header, create_test_user, login_user


@pytest.mark.anyio
async def test_creazione_user_senza_campi(client: AsyncClient):
  response = await client.post('/api/users', json={"email": "esempio@test.it", "password":"Testesempio123!"})
  assert response.status_code == 422
  assert 'nome' in response.text


@pytest.mark.anyio
async def test_creazione_user_mail_duplicata(client: AsyncClient):
  await create_test_user(client)
  response = await client.post('/api/users', json={"email": "test@esempio.com", "password":"TestPassword2", "nome": "nomeTest2", "cognome": "CognomeTest2"})
  assert response.status_code == 400
  assert response.json()['detail'] == 'Email già registrata'


@pytest.mark.anyio
async def test_creazione_user(client: AsyncClient):
  response = await client.post('/api/users', json={"email": "esempio@test.it", "password":"Testesempio123!", "nome": "nuovo_user_test", "cognome": "nuovo_user_test"})
  assert response.status_code == 201
  data = response.json()
  assert data['email'] == 'esempio@test.it'
  assert data['nome'] == 'nuovo_user_test'
  assert data['cognome'] == 'nuovo_user_test'
  assert 'id' in data
  assert 'password' or 'password_hash' not in data