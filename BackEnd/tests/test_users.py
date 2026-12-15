import pytest
from httpx import AsyncClient
from unittest.mock import patch, AsyncMock

from tests.conftest import make_auth_header, create_test_user, login_user, create_forgotten_pw_token, db_session
from auth.jwt import jwt_create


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


@pytest.mark.anyio
async def test_email_password_dimenticata(client: AsyncClient):
  await create_test_user(client)

  with patch('router.users.send_forgotten_pw_email', new_callable=AsyncMock) as mock_send:
    response = await client.post('api/users/password_dimenticata', json={"email": "test@esempio.com"})
    assert response.status_code == 202
    mock_send.assert_awaited_once()
    kwargs = mock_send.call_args.kwargs
    assert kwargs['mail_recipient'] == 'test@esempio.com'
    assert kwargs['nome_user'] == 'NomeTest'
    assert 'token' in kwargs


@pytest.mark.anyio
async def test_login(client: AsyncClient):
  user_data = await create_test_user(client)

  response = await client.post('/api/users/login', data={"username": "test@esempio.com", "password": "Testpassword"})
  assert response.status_code == 200
  data = response.json()
  assert 'access_token' in data
  assert data['type'] == 'bearer'
  assert data['access_token'] == jwt_create({"sub": str(user_data['id'])})


@pytest.mark.anyio
async def test_login_credenziali_sbagliate(client: AsyncClient):
  user_data = await create_test_user(client)

  response = await client.post('/api/users/login', data={"username": "test@esempio.com", "password": "Testpassword2"})
  assert response.status_code == 401
  assert response.json()['detail'] == 'Email o password non corrette'
  response = await client.post('/api/users/login', data={"username": "test2@esempio.com", "password": "Testpassword"})
  assert response.status_code == 401
  assert response.json()['detail'] == 'Email o password non corrette'


@pytest.mark.anyio
async def test_me(client: AsyncClient):
  user = await create_test_user(client)
  token = await login_user(client)
  auth_header = make_auth_header(token)

  response = await client.get('/api/users/me', headers=auth_header)
  data = response.json()
  for key in ('email', 'nome', 'cognome', 'id'):
    assert data[key] == user[key]


@pytest.mark.anyio
async def test_cambio_password_loggato(client: AsyncClient):
  user = await create_test_user(client)
  token = await login_user(client)
  auth_header = make_auth_header(token)

  response = await client.patch('/api/users/me/password', json={"current_password": "Testpassword", "new_password":"NuovaPasswordTest"}, headers=auth_header)
  assert response.status_code == 200
  new_token = await login_user(client, password="NuovaPasswordTest")
  assert new_token is not None


@pytest.mark.anyio
async def test_cambio_password_pw_sbagliata(client: AsyncClient):
  user = await create_test_user(client)
  token = await login_user(client)
  auth_header = make_auth_header(token)

  response = await client.patch('/api/users/me/password', json={"current_password": "Testpassword2", "new_password":"NuovaPasswordTest"}, headers=auth_header)
  assert response.status_code == 400
  assert response.json()['detail'] == 'Password vecchia non corretta o uguale a password nuova'


@pytest.mark.anyio
async def test_cambio_password_no_login(client: AsyncClient):
  user = await create_test_user(client)

  response = await client.patch('/api/users/me/password', json={"current_password": "Testpassword2", "new_password":"NuovaPasswordTest"})
  assert response.status_code == 401
  assert response.json()['detail'] == 'Not authenticated'


@pytest.mark.anyio
async def test_patch_user(client: AsyncClient):
  user = await create_test_user(client)
  token = await login_user(client)
  auth_header = make_auth_header(token)

  response = await client.patch(f"/api/users/{user['id']}", json={"nome":"NuovoNome"}, headers=auth_header)
  assert response.status_code == 200
  assert response.json()['nome'] == 'NuovoNome'


@pytest.mark.anyio
async def test_patch_user_no_login(client: AsyncClient):
  user = await create_test_user(client)
  response = await client.patch(f"/api/users/{user['id']}", json={"nome":"NuovoNome"})
  assert response.status_code == 401


@pytest.mark.anyio
async def test_patch_user_mail_usata(client: AsyncClient):
  user = await create_test_user(client)
  token = await login_user(client)
  auth_header = make_auth_header(token)
  other_user = await create_test_user(client, email='test2@esempio.com')

  response = await client.patch(f"/api/users/{user['id']}", json={"email":"test2@esempio.com"}, headers=auth_header)
  assert response.status_code == 400
  assert response.json()['detail'] == 'Indirizzo mail è già assegnato ad un utente'


@pytest.mark.anyio
async def test_pw_reset(client: AsyncClient, create_forgotten_pw_token: dict[str]):
  response = await client.post('/api/users/password_reset', json={"token": create_forgotten_pw_token['token'], "new_password": "Testpassword2"})
  assert response.status_code == 200
  #Controllo se il token è stato cancellato
  response = await client.post('/api/users/password_reset', json={"token": create_forgotten_pw_token['token'], "new_password": "Testpassword3"})
  assert response.status_code == 400


@pytest.mark.anyio
async def test_pw_reset_token_sbagliato(client: AsyncClient):
  response = await client.post('/api/users/password_reset', json={"token": "esempiotokenerrato", "new_password": "Testpassword2"})
  assert response.status_code == 400