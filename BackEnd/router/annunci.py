from fastapi import Depends, status, APIRouter, HTTPException, Query
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, table, column, or_
from typing import Annotated
from math import ceil

from database import get_db
from models.annuncio_models import Annuncio
from schemas.annuncio_schemas import AnnuncioResponse, AnnuncioCreate, AnnuncioPatch, ListaAnnunciPaginata
from schemas.query_params_schemas import ListaAnnunciParametriRicerca
from auth import jwt

router = APIRouter(
  prefix='/api/annunci',
  tags=['Annunci']
)


@router.get('/', response_model=ListaAnnunciPaginata)
async def get_all_annunci(db: Annotated[AsyncSession, Depends(get_db)],
                    filter_params: Annotated[ListaAnnunciParametriRicerca, Query()],
                    ofs: Annotated[int, Query(ge=0, description='Numero di elementi da saltare per la paginazione, deve essere maggiore o uguale a 0, default è 0')] = 0,
                    lim: Annotated[int, Query(ge=1, le=50, description='Numero di elementi da ritornare per ogni pagina, deve essere uguale o inferiore a 50, default è 50')] = 50
                    ):
  #inserire vari parametri di ricerca
  filtri = []
  if filter_params.q is not None:
    q = filter_params.q.strip()
    if len(q) > 0:
      q = f'%{filter_params.q.strip()}%'
      filtri.append(or_(Annuncio.titolo.ilike(q), Annuncio.job_title.ilike(q), Annuncio.contenuto.ilike(q)))
  if filter_params.id is not None:
    filtri.append(Annuncio.id == filter_params.id)
  if filter_params.pub is not None:
    filtri.append(Annuncio.pubblicato == filter_params.pub)
  if filter_params.cat_id is not None:
    filtri.append(Annuncio.categoria_id == filter_params.cat_id)
  if filter_params.scat_id is not None:
    filtri.append(Annuncio.sub_categoria_id == filter_params.scat_id)
  if filter_params.tc_id is not None:
    filtri.append(Annuncio.tipo_contratto_id == filter_params.tc_id)
  if filter_params.mo_id is not None:
    filtri.append(Annuncio.monte_ore_id == filter_params.mo_id)
  if filter_params.sw is not None:
    filtri.append(Annuncio.smart_working == filter_params.sw)
  if filter_params.smin is not None:
    filtri.append(Annuncio.salario_min >= filter_params.smin)
  if filter_params.smax is not None:
    filtri.append(Annuncio.salario_max <= filter_params.smax)
  if filter_params.sun_id is not None:
    filtri.append(Annuncio.unita_erogazione_salario_id == filter_params.sun_id)
  if filter_params.pub_da is not None:
    filtri.append(Annuncio.datetime_pubblicazione >= filter_params.pub_da)
  if filter_params.pub_a is not None:
    filtri.append(Annuncio.datetime_pubblicazione <= filter_params.pub_a)
  if filter_params.r_id is not None:
    filtri.append(Annuncio.regione_id == filter_params.r_id)
  if filter_params.c_id is not None:
    filtri.append(Annuncio.citta_id == filter_params.c_id)
  if filter_params.f_id is not None:
    filtri.append(Annuncio.formazione_id == filter_params.f_id)

  stmt = select(Annuncio).options(
    selectinload(Annuncio.codice_lingua),
    selectinload(Annuncio.categoria),
    selectinload(Annuncio.sub_categoria),
    selectinload(Annuncio.tipo_contratto),
    selectinload(Annuncio.monte_ore),
    selectinload(Annuncio.codice_valuta),
    selectinload(Annuncio.unita_erogazione_salario),
    selectinload(Annuncio.regione),
    selectinload(Annuncio.citta),
    selectinload(Annuncio.formazione)
    ).where(*filtri).order_by(Annuncio.datetime_pubblicazione.desc()).limit(lim).offset(ofs)
  annunci_query = await db.scalars(stmt)
  annunci = annunci_query.all()
  
  tot_ann = await db.scalar(select(func.count(Annuncio.id)).where(*filtri))
  tot_pag = ceil(tot_ann / lim)
  pag_corr = (ofs // lim) +1
  has_more = ofs + len(annunci) < tot_ann
  return ListaAnnunciPaginata(annunci= [AnnuncioResponse.model_validate(annuncio) for annuncio in annunci],
                              offset=ofs,
                              limit=lim,
                              tot_annunci=tot_ann,
                              tot_pagine=tot_pag,
                              pag_corrente=pag_corr,
                              has_more=has_more)
  

@router.get('/{annuncio_id}', response_model=AnnuncioResponse)
async def get_one_annuncio(annuncio_id: int, db: Annotated[AsyncSession, Depends(get_db)],
                     auth: Annotated[None, Depends(jwt.VerifyJWT(return_user_id=False))]):
  
  annuncio_query = await db.scalars(select(Annuncio).options(
    selectinload(Annuncio.codice_lingua), selectinload(Annuncio.categoria), selectinload(Annuncio.sub_categoria), selectinload(Annuncio.tipo_contratto), selectinload(Annuncio.monte_ore), selectinload(Annuncio.codice_valuta), selectinload(Annuncio.unita_erogazione_salario), selectinload(Annuncio.regione), selectinload(Annuncio.citta), selectinload(Annuncio.formazione)
    ).where(Annuncio.id == annuncio_id))
  annuncio = annuncio_query.first()
  if annuncio is None:
    raise HTTPException(status.HTTP_404_NOT_FOUND, detail='Errore: L\'annuncio selezionato non è presente nel DB')
  else:
    return annuncio


@router.post('/', status_code=status.HTTP_201_CREATED, response_model=AnnuncioResponse)
async def post_annuncio(nuovo_annuncio: AnnuncioCreate, db: Annotated[AsyncSession, Depends(get_db)],
                  auth: Annotated[None, Depends(jwt.VerifyJWT(return_user_id=False))]):
  
  nuovo_annuncio_db = Annuncio(**nuovo_annuncio.model_dump())
  db.add(nuovo_annuncio_db)
  await db.commit()
  await db.refresh(nuovo_annuncio_db, attribute_names=['codice_lingua', 'categoria', 'sub_categoria', 'tipo_contratto', 'monte_ore', 'codice_valuta', 'unita_erogazione_salario', 'regione', 'citta', 'formazione'])
  return nuovo_annuncio_db


@router.put('/{annuncio_id}', response_model=AnnuncioResponse)
async def put_post(annuncio_id: int, annuncio_modificato: AnnuncioCreate, db: Annotated[AsyncSession, Depends(get_db)],
             auth: Annotated[None, Depends(jwt.VerifyJWT(return_user_id=False))]):
  
  #Put crea una nuova risorsa o rimpiazza la risorsa identificata col contenuto della risposta, è un update completo
  annuncio_query = await db.scalars(select(Annuncio).where(Annuncio.id == annuncio_id))
  annuncio = annuncio_query.first()
  if annuncio is None:
    raise HTTPException(status.HTTP_404_NOT_FOUND, detail='Errore: L\'annuncio selezionato non è presente nel DB')
  update_data = annuncio_modificato.model_dump()
  for key, value in update_data.items():
    setattr(annuncio, key, value)
  await db.commit()
  await db.refresh(annuncio, attribute_names=['codice_lingua', 'categoria', 'sub_categoria', 'tipo_contratto', 'monte_ore', 'codice_valuta', 'unita_erogazione_salario', 'regione', 'citta', 'formazione'])
  return annuncio


@router.patch('/{annuncio_id}', response_model=AnnuncioResponse)
async def patch_post(annuncio_id: int, annuncio_modificato: AnnuncioPatch, db: Annotated[AsyncSession, Depends(get_db)],
             auth: Annotated[None, Depends(jwt.VerifyJWT(return_user_id=False))]):
  
  #Patch è un update parziale
  annuncio_query = await db.scalars(select(Annuncio).where(Annuncio.id == annuncio_id))
  annuncio = annuncio_query.first()
  if annuncio is None:
    raise HTTPException(status.HTTP_404_NOT_FOUND, detail='Errore: L\'annuncio selezionato non è presente nel DB')

  update_data = annuncio_modificato.model_dump(exclude_unset=True)
  for key, value in update_data.items():
    setattr(annuncio, key, value)

  await db.commit()
  await db.refresh(annuncio, attribute_names=['codice_lingua', 'categoria', 'sub_categoria', 'tipo_contratto', 'monte_ore', 'codice_valuta', 'unita_erogazione_salario', 'regione', 'citta', 'formazione'])
  return annuncio


@router.delete('/{annuncio_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_annuncio(annuncio_id: int, db: Annotated[AsyncSession, Depends(get_db)],
                     auth: Annotated[None, Depends(jwt.VerifyJWT(return_user_id=False))]):

  annuncio_query = await db.scalars(select(Annuncio).where(Annuncio.id == annuncio_id))
  annuncio = annuncio_query.first()
  if annuncio is None:
    raise HTTPException(status.HTTP_404_NOT_FOUND, detail='Errore: L\'annuncio selezionato non è presente nel DB')
  else:
    await db.delete(annuncio)
    await db.commit()