import pytest
from httpx import AsyncClient

from tests.conftest import auth_header, create_test_user, login_user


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