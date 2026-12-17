from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class CodiceLingua(Base):
  __tablename__ = "codice_lingua"

  id: Mapped[int] = mapped_column(primary_key=True)
  codice: Mapped[str] = mapped_column(String(4), nullable=False, unique=True)


class Categoria(Base):
  __tablename__ = "categoria"

  id: Mapped[int] = mapped_column(primary_key=True)
  categoria: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)


class SubCategoria(Base):
  __tablename__ = "sub_categoria"

  id: Mapped[int] = mapped_column(primary_key=True)
  sub_categoria: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
  categorie_id = mapped_column(ForeignKey("categoria.id", ondelete="CASCADE"))


class TipoContratto(Base):
  __tablename__ = "tipo_contratto"

  id: Mapped[int] = mapped_column(primary_key=True)
  tipo: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)


class MonteOre(Base):
  __tablename__ = "monte_ore"

  id: Mapped[int] = mapped_column(primary_key=True)
  monte_ore: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)


class CodiceValuta(Base):
  __tablename__ = "codice_valuta"

  id: Mapped[int] = mapped_column(primary_key=True)
  codice: Mapped[str] = mapped_column(String(4), nullable=False, unique=True)


class UnitaErogazioneSalario(Base):
  __tablename__ = "unita_erogazione_salario"

  id: Mapped[int] = mapped_column(primary_key=True)
  unita: Mapped[str] = mapped_column(String(20), nullable=False, unique=True)


class Regione(Base):
  __tablename__ = "regione"

  id: Mapped[int] = mapped_column(primary_key=True)
  regione: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)


class Citta(Base):
  __tablename__ = "citta"

  id: Mapped[int] = mapped_column(primary_key=True)
  citta: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
  regione_id = mapped_column(ForeignKey("regione.id", ondelete="SET NULL"))


class Formazione(Base):
  __tablename__ = "formazione"

  id: Mapped[int] = mapped_column(primary_key=True)
  titolo: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)