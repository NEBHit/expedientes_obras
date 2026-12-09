#Relacion N a N entre Expediente, Inspector y Esatdo Inspeccion. 
#Esta relacion Guarda los distintos estados por los que pasa el Expediente y registra las fecha
from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import Column, DateTime, func
from datetime import datetime
from typing import Optional, TYPE_CHECKING


if TYPE_CHECKING:
    from models.expediente_model import ExpedienteModel
    from models.inspector_model import InspectorModel
    from models.estadoInspeccion_model import EstadoInspeccionModel

class Expediente_Inspector_EstadoInspeccionModel(SQLModel, table=True):
    __tablename__ = "Expediente_Inspector_EstadoInspeccion"
    
    idRelacion: int | None = Field(default=None, primary_key=True)
    
    idExpediente: int = Field(foreign_key="Expediente.idExpediente", index=True)
    idInspector: int = Field(foreign_key="Inspector.idInspector", index=True)
    idEstadoInspeccion: int = Field(foreign_key="EstadoInspeccion.idEstadoInspeccion", index=True)

    fechaCambioEstado: datetime = Field(sa_column=Column(DateTime, server_default=func.now()))

    observaciones: Optional[str] = Field(default=None, nullable=True)

    idUsuario: int | None = Field(foreign_key="Usuario.idUsuario", nullable=False)

    expediente: Optional["ExpedienteModel"] = Relationship(back_populates="estados_inspeccion")
    inspector: Optional["InspectorModel"] = Relationship(back_populates="estados_inspeccion")
    estado: Optional["EstadoInspeccionModel"] = Relationship(back_populates="expedientes_inspeccion")
 
    class Config:
        from_attributes = True