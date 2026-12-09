from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import Column, DateTime, Date, func
from datetime import datetime, date
from typing import Optional, List, TYPE_CHECKING


if TYPE_CHECKING:
    from models.expediente_model import ExpedienteModel
    from models.expediente_estadoExpediente_model import (Expediente_EstadoExpedienteModel)
    from models.expediente_tipoObra_model import (Expediente_TipoObraModel)
    from models.usuario_model import UsuarioModel
    from models.tipoPago_model import TipoPagoModel

class Expediente_CicloModel(SQLModel, table=True):
    __tablename__ = "Expediente_Ciclo"

    idCiclo: int | None = Field( default=None, primary_key=True)
    idExpediente: int = Field(foreign_key="Expediente.idExpediente", index=True)
    nroCiclo: int = Field(nullable=False)
    fechaInicio: datetime = Field(sa_column=Column(DateTime,server_default=func.now(),nullable=False))
    fechaFin: Optional[datetime] = Field(default=None,nullable=True)
    motivo: Optional[str] = Field(default=None,nullable=True)
    fechaArchivo: Optional[datetime] = Field(default=None, nullable=True)
    observacionArchivo: Optional[str] = Field(default=None, nullable=True)
    idUsuarioArchivo: Optional[int] = Field(default=None, foreign_key="Usuario.idUsuario", nullable=True)
    fechaRecuperacion: Optional[datetime] = Field(default=None, nullable=True)
    idTipoPago: Optional[int] = Field(default=None, foreign_key="TipoPago.idTipoPago", nullable=True)
    fechaPagoContado: Optional[date] = Field(default=None, sa_column=Column(Date, nullable=True))
    cantCuotas: Optional[int] = Field(default=None, nullable=True)
    fechaPagoPrimerCta: Optional[date] = Field(default=None, sa_column=Column(Date, nullable=True))
    fechaPagoUltimaCta: Optional[date] = Field(default=None, sa_column=Column(Date, nullable=True))

    # Relaciones
    expediente: Optional["ExpedienteModel"] = Relationship(back_populates="ciclos")
    estados: List["Expediente_EstadoExpedienteModel"] = Relationship(back_populates="ciclo")
    tipos: List["Expediente_TipoObraModel"] = Relationship(back_populates="ciclo")
    usuario_archivo: Optional["UsuarioModel"] = Relationship()
    tipo_pago: Optional["TipoPagoModel"] = Relationship()

    class Config:
        from_attributes = True