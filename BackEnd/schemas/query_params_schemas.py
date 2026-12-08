from pydantic import BaseModel, Field, field_validator
from typing import Annotated
from datetime import datetime, date, UTC


class ListaAnnunciParametriRicerca(BaseModel):
  q: str | None = Field(min_length=1, max_length=500, default=None)
  id:  int | None = Field(ge=1, default=None)
  pub: bool | None = Field(default=None)
  cat_id: list[NumPositivo] | None = Field(default=None)
  scat_id: list[NumPositivo] | None = Field(default=None)
  tc_id: list[NumPositivo] | None = Field(default=None)
  mo_id: list[NumPositivo] | None = Field(default=None)
  sw: bool | None = Field(default=None)
  smin: int | None = Field(ge=1, default=None)
  smax: int | None = Field(ge=1, default=None)
  sun_id: int | None = Field(ge=1, default=None)
  pub_da: datetime | date | None = Field(default=None)
  pub_a: datetime | date | None = Field(default=None)
  r_id: list[NumPositivo] | None = Field(default=None)
  c_id: list[NumPositivo] | None = Field(default=None)
  f_id: list[NumPositivo] | None = Field(default=None)

  @field_validator('pub_da', mode='after')
  @classmethod
  def pub_da_validation(cls, date_value: datetime | date | None) -> datetime | None:
    if date_value is None:
      return None
    if isinstance(date_value, date):
      converted_date = datetime(year=date_value.year, month=date_value.month, day=date_value.day, tzinfo=UTC)
      #print('date:', converted_date)
      return converted_date
    
    converted_date = datevalue_conv(date_value=date_value)
    #print('datetime:', converted_date)
    return converted_date

  @field_validator('pub_a', mode='after')
  @classmethod
  def pub_a_validation(cls, date_value: datetime | date | None) -> datetime | None:
    if date_value is None:
        return None
    if isinstance(date_value, date):
      converted_date = datetime(year=date_value.year, month=date_value.month, day=date_value.day, hour=23, minute=59, second=59, microsecond=999999, tzinfo=UTC)
      #print('date:', converted_date)
      return converted_date
      
    converted_date = datevalue_conv(date_value=date_value)
    #print('datetime:', converted_date)
    return converted_date


NumPositivo = Annotated[int, Field(ge=1)]

def datevalue_conv(date_value: datetime) -> datetime:
  if date_value.tzinfo == UTC:
    return date_value
  
  converted_date = date_value.astimezone(UTC)
  #print('Convertiti:', converted_date.tzinfo, converted_date,'\n', 'Vecchi:', date_value)
  return converted_date