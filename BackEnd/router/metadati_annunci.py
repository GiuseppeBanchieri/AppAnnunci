from fastapi import Depends, APIRouter
from typing import Annotated
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, literal, union_all, inspect, Integer

from database import get_db
from schemas.metadati_annunci_schemas import MetadatiAnnunciResponse, MetadatiAnnuncioSingoloResponse
from models.annuncio_metadati_models import CodiceLingua, Categoria, SubCategoria, TipoContratto, MonteOre, CodiceValuta, UnitaErogazioneSalario, Regione, Citta, Formazione


router = APIRouter(
  prefix="/api/metadati/annunci",
  tags=["Metadati annunci"]
)

@router.get("", response_model= MetadatiAnnunciResponse)
async def get_metadati_annunci(db: Annotated[AsyncSession, Depends(get_db)]):
  
  tables = (CodiceLingua, Categoria, TipoContratto, MonteOre, CodiceValuta, UnitaErogazioneSalario, Regione, Formazione, SubCategoria, Citta)
  select_stmt = []
  for table in tables:
    #Le tabelle dei metadati hanno 2 colonne o 3 colonne, in caso ci dovesse essere una FK a un'altra tabella metadati
    #La prima colonna è sempre id (int), la seconda il nome dell'entità rappresentata (str), la terza una FK (int)
    cols = inspect(table).columns
    if len(cols) == 2:
      stmt = select(literal(table.__tablename__), cols[0], cols[1], literal(None, type_=Integer))
    else:
      stmt = select(literal(table.__tablename__), cols[0], cols[1], cols[2])
    select_stmt.append(stmt)
  query = (await db.execute(union_all(*select_stmt))).all()

  metadati = MetadatiAnnunciResponse()
  if query is None or len(query) == 0:
    return metadati
  
  for row in query:
    attr = metadati.__getattribute__(row[0])
    row_schema = MetadatiAnnuncioSingoloResponse(id= row[1], nome=row[2], parent_id=row[3])
    attr.append(row_schema)

  return metadati