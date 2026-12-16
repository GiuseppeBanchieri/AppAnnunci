from pydantic import BaseModel, ConfigDict, Field


class MetadatiAnnunciResponse(BaseModel):
  codice_lingua: list[MetadatiAnnuncioSingoloResponse | None] = Field(default= [])
  categoria: list[MetadatiAnnuncioSingoloResponse | None] = Field(default= [])
  sub_categoria: list[MetadatiAnnuncioSingoloResponse | None] = Field(default= [])
  tipo_contratto: list[MetadatiAnnuncioSingoloResponse | None] = Field(default= [])
  monte_ore: list[MetadatiAnnuncioSingoloResponse| None] = Field(default= [])
  codice_valuta: list[MetadatiAnnuncioSingoloResponse | None] = Field(default= [])
  unita_erogazione_salario: list[MetadatiAnnuncioSingoloResponse | None] = Field(default= [])
  regione: list[MetadatiAnnuncioSingoloResponse | None] = Field(default= [])
  citta: list[MetadatiAnnuncioSingoloResponse | None] = Field(default= [])
  formazione: list[MetadatiAnnuncioSingoloResponse | None] = Field(default= [])

  model_config = ConfigDict(from_attributes=True)

class MetadatiAnnuncioSingoloResponse(BaseModel):
  id: int = Field(ge= 1)
  nome: str = Field(min_length= 1, max_length= 500)
  parent_id: int | None = Field(default= None, ge= 1)

class CodiceLinguaResponse(BaseModel):
  id: int | None = Field(default= None)
  codice: str | None = Field(default= None)
  model_config = ConfigDict(from_attributes=True)

class CategoriaResponse(BaseModel):
  id: int | None = Field(default= None)
  categoria: str | None = Field(default= None)
  model_config = ConfigDict(from_attributes=True)

class SubCategoriaResponse(BaseModel):
  id: int | None = Field(default= None)
  sub_categoria: str | None = Field(default= None)
  model_config = ConfigDict(from_attributes=True)

class TipoContrattoResponse(BaseModel):
  id: int | None = Field(default= None)
  tipo: str | None = Field(default= None)
  model_config = ConfigDict(from_attributes=True)

class MonteOreResponse(BaseModel):
  id: int | None = Field(default= None)
  monte_ore: str | None = Field(default= None)
  model_config = ConfigDict(from_attributes=True)
  
class CodiceValutaResponse(BaseModel):
  id: int | None = Field(default= None)
  codice: str | None = Field(default= None)
  model_config = ConfigDict(from_attributes=True)
  
class UnitaErogazioneSalarioResponse(BaseModel):
  id: int | None = Field(default= None)
  unita: str | None = Field(default= None)
  model_config = ConfigDict(from_attributes=True)
  
class RegioneResponse(BaseModel):
  id: int | None = Field(default= None)
  regione: str | None = Field(default= None)
  model_config = ConfigDict(from_attributes=True)
  
class CittaResponse(BaseModel):
  id: int | None = Field(default= None)
  citta: str | None = Field(default= None)
  model_config = ConfigDict(from_attributes=True)
  
class FormazioneResponse(BaseModel):
  id: int | None = Field(default= None)
  titolo: str | None = Field(default= None)
  model_config = ConfigDict(from_attributes=True)