import pytest
from httpx import AsyncClient
from datetime import datetime, UTC, timedelta

from tests.conftest import make_auth_header, create_test_user, login_user


@pytest.mark.anyio
async def test_get_annunci_vuoto(client: AsyncClient):
  response = await client.get('/api/annunci')

  assert response.status_code == 200
  data = response.json()
  assert data['annunci'] == []
  assert data['offset'] == 0
  assert data['limit'] == 50
  assert data['tot_annunci'] == 0
  assert data['tot_pagine'] == 0
  assert data['pag_corrente'] == 1
  assert data['has_more'] == False


@pytest.mark.anyio
async def test_get_annuncio_404(client: AsyncClient):

  user = await create_test_user(client)
  token = await login_user(client)
  auth_header = make_auth_header(token)

  response = await client.get('/api/annunci/99', headers=auth_header)
  assert response.status_code == 404
  assert response.json()['detail'] == 'Errore: L\'annuncio selezionato non è presente nel DB'


@pytest.mark.anyio
async def test_paginazione(client: AsyncClient, add_annuncio_metadata: dict[str, int]):
  user = await create_test_user(client)
  token = await login_user(client)
  auth_header = make_auth_header(token)

  n_annunci = 10
  for i in range(n_annunci):
    test_val = 'test' + str(i)
    req_payload = {
      "titolo": test_val,
      "contenuto": test_val,
      "pubblicato": True,
      "smart_working": False,
      "job_title": test_val,
      "salario_min": 20000+i,
      "salario_max": 23000+i,
      "datetime_pubblicazione": str(datetime.now(UTC)),
      "datetime_chiusura": None,
      **add_annuncio_metadata
    }
    post_response = await client.post('/api/annunci',json=req_payload,headers=auth_header)
    assert post_response.status_code == 201

  response = await client.get('/api/annunci')
  assert response.status_code == 200
  data = response.json()
  assert data['tot_annunci'] == n_annunci
  assert len(data['annunci']) == n_annunci
  assert data['tot_pagine'] == 1
  assert data['pag_corrente'] == 1
  assert data['has_more'] == False

  n_lim = 5
  response = await client.get(f'api/annunci?lim={n_lim}')
  data = response.json()
  assert response.status_code == 200
  assert data['tot_annunci'] == n_annunci
  assert len(data['annunci']) == n_annunci - n_lim
  assert data['tot_pagine'] == 2
  assert data['pag_corrente'] == 1
  assert data['has_more'] == True

  n_offset = 5
  response = await client.get(f'api/annunci?ofs={n_offset}&lim={n_lim}')
  data = response.json()
  assert response.status_code == 200
  assert data['tot_annunci'] == n_annunci
  assert len(data['annunci']) == n_annunci - n_lim
  assert data['tot_pagine'] == 2
  assert data['pag_corrente'] == 2
  assert data['has_more'] == False


@pytest.mark.anyio
async def test_filtri(client: AsyncClient, add_annuncio_metadata: dict[str, int]):
  user = await create_test_user(client)
  token = await login_user(client)
  auth_header = make_auth_header(token)

  test_val = 'test'
  req_payload = {
    "titolo": test_val,
    "contenuto": test_val,
    "pubblicato": True,
    "smart_working": False,
    "job_title": test_val,
    "salario_min": 20000,
    "salario_max": 23000,
    "datetime_pubblicazione": str(datetime.now(UTC)),
    "datetime_chiusura": None,
    **add_annuncio_metadata
  }
  post_response = await client.post('/api/annunci',
                               json=req_payload,
                               headers=auth_header)
  assert post_response.status_code == 201

  response = await client.get(f'/api/annunci?q=test&pub=true&cat_id={add_annuncio_metadata['categoria_id']}&scat_id={add_annuncio_metadata['sub_categoria_id']}&r_id={add_annuncio_metadata['regione_id']}&c_id={add_annuncio_metadata['citta_id']}')
  assert response.status_code == 200
  data = response.json()
  assert len(data['annunci']) == 1
  for key in add_annuncio_metadata.keys():
    assert data['annunci'][0][key[:-3]]['id'] == add_annuncio_metadata[key]

  response = await client.get('/api/annunci?q=test&pub=false')
  data = response.json()
  assert len(data['annunci']) == 0

  response = await client.get('/api/annunci?q=test&pub=true&smin=25000')
  data = response.json()
  assert len(data['annunci']) == 0

  response = await client.get(f'/api/annunci?pub_a={datetime.today()}')
  data = response.json()
  assert datetime.now(UTC) - timedelta(seconds=1) <= datetime.fromisoformat(data['annunci'][0]['datetime_pubblicazione']) <= datetime.now(UTC) + timedelta(seconds=1)


@pytest.mark.anyio
async def test_post_annuncio(client: AsyncClient, add_annuncio_metadata: dict[str, int]):
  user = await create_test_user(client)
  token = await login_user(client)
  auth_header = make_auth_header(token)

  test_val = 'test'
  req_payload = {
    "titolo": test_val,
    "contenuto": test_val,
    "pubblicato": True,
    "smart_working": False,
    "job_title": test_val,
    "salario_min": 20000,
    "salario_max": 23000,
    "datetime_pubblicazione": str(datetime.now(UTC)),
    "datetime_chiusura": None,
    **add_annuncio_metadata
  }

  response = await client.post('/api/annunci',
                               json=req_payload,
                               headers=auth_header)

  assert response.status_code == 201
  data = response.json()

  for key in ('titolo', 'contenuto', 'pubblicato', 'smart_working', 'job_title', 'salario_min', 'salario_max', 'datetime_chiusura'):
    assert data[key] == req_payload[key]

  assert datetime.now(UTC) - timedelta(seconds=1) <= datetime.fromisoformat(data['datetime_pubblicazione']) <= datetime.now(UTC) + timedelta(seconds=1)
  
  for key in add_annuncio_metadata.keys():
    #slice per togliere _id dalle chiavi dell'oggetto in modo che corrispondano alle chiavi ritornate dall'api, che a loro volta hanno dentro il valore e l'id
    assert data[key[:-3]]['id'] == add_annuncio_metadata[key]


@pytest.mark.anyio
async def test_post_annuncio_non_loggato(client: AsyncClient, add_annuncio_metadata: dict[str, int]):
  test_val = 'test'
  req_payload = {
    "titolo": test_val,
    "contenuto": test_val,
    "pubblicato": True,
    "smart_working": False,
    "job_title": test_val,
    "salario_min": 20000,
    "salario_max": 23000,
    "datetime_pubblicazione": str(datetime.now(UTC)),
    "datetime_chiusura": None,
    **add_annuncio_metadata
  }

  response = await client.post('/api/annunci', json=req_payload)
  assert response.status_code == 401
  assert response.json()['detail'] == 'Not authenticated'


@pytest.mark.anyio
async def test_patch_annuncio(client: AsyncClient, add_annuncio_metadata: dict[str, int]):
  user = await create_test_user(client)
  token = await login_user(client)
  auth_header = make_auth_header(token)

  test_val = 'test'
  req_payload = {
    "titolo": test_val,
    "contenuto": test_val,
    "pubblicato": True,
    "smart_working": False,
    "job_title": test_val,
    "salario_min": 20000,
    "salario_max": 23000,
    "datetime_pubblicazione": str(datetime.now(UTC)),
    "datetime_chiusura": None,
    **add_annuncio_metadata
  }
  response = await client.post('/api/annunci', json=req_payload, headers=auth_header)

  annuncio_id = response.json()['id']
  titolo_patch = 'Titolo nuovo per Patch test'
  patch_response = await client.patch(f'/api/annunci/{annuncio_id}', json={"titolo":titolo_patch}, headers=auth_header)

  assert patch_response.status_code == 200
  data = patch_response.json()
  assert data['titolo'] == titolo_patch
  assert data['contenuto'] == test_val


@pytest.mark.anyio
async def test_put_annuncio(client: AsyncClient, add_annuncio_metadata: dict[str, int]):
  user = await create_test_user(client)
  token = await login_user(client)
  auth_header = make_auth_header(token)

  test_val = 'test'
  req_payload = {
    "titolo": test_val,
    "contenuto": test_val,
    "pubblicato": True,
    "smart_working": False,
    "job_title": test_val,
    "salario_min": 20000,
    "salario_max": 23000,
    "datetime_pubblicazione": str(datetime.now(UTC)),
    "datetime_chiusura": None,
    **add_annuncio_metadata
  }
  response = await client.post('/api/annunci', json=req_payload, headers=auth_header)

  annuncio_id = response.json()['id']
  titolo_put = 'Titolo nuovo per Patch test'
  req_payload['titolo'] = titolo_put #Aggiorno il titolo nell'oggetto ma lo rimando tutto visto che stiamo testando PUT

  put_response = await client.put(f'/api/annunci/{annuncio_id}', json=req_payload, headers=auth_header)

  assert put_response.status_code == 200
  data = put_response.json()
  assert data['titolo'] == titolo_put
  assert data['contenuto'] == test_val