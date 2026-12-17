import pytest
from httpx import AsyncClient


@pytest.mark.anyio
async def test_metadati_vuoto(client: AsyncClient):

  response = await client.get("/api/metadati/annunci")
  data = response.json()
  assert response.status_code == 200
  assert data["codice_lingua"] == []
  assert data["categoria"] == []
  assert data["sub_categoria"] == []
  assert data["tipo_contratto"] == []
  assert data["monte_ore"] == []
  assert data["codice_valuta"] == []
  assert data["unita_erogazione_salario"] == []
  assert data["regione"] == []
  assert data["citta"] == []
  assert data["formazione"] == []


@pytest.mark.anyio
async def test_metadati(client: AsyncClient, add_annuncio_metadata: dict[str, int]):

  response = await client.get("/api/metadati/annunci")
  data = response.json()
  assert response.status_code == 200
  assert data["codice_lingua"][0]["id"] == add_annuncio_metadata["codice_lingua_id"]
  assert data["categoria"][0]["id"] == add_annuncio_metadata["categoria_id"]
  assert data["sub_categoria"][0]["id"] == add_annuncio_metadata["sub_categoria_id"]
  assert data["tipo_contratto"][0]["id"] == add_annuncio_metadata["tipo_contratto_id"]
  assert data["monte_ore"][0]["id"] == add_annuncio_metadata["monte_ore_id"]
  assert data["codice_valuta"][0]["id"] == add_annuncio_metadata["codice_valuta_id"]
  assert data["unita_erogazione_salario"][0]["id"] == add_annuncio_metadata["unita_erogazione_salario_id"]
  assert data["regione"][0]["id"] == add_annuncio_metadata["regione_id"]
  assert data["citta"][0]["id"] == add_annuncio_metadata["citta_id"]
  assert data["formazione"][0]["id"] == add_annuncio_metadata["formazione_id"]