#Relacion N a N entre Expedeinte y Esatdo Expediente. 
#Esta relacion Guarda los distintos estados por los que pasa el Expediente y registra las fecha
from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import Column, DateTime, func
from datetime import datetime
from typing import Optional, TYPE_CHECKING


if TYPE_CHECKING:
    from models.expediente_model import ExpedienteModel
    from models.estadoExpediente_model import EstadoExpedienteModel
    from models.usuario_model import UsuarioModel
    from models.expediente_ciclo_model import Expediente_CicloModel
    from models.inspector_model import InspectorModel
    from models.estadoInspeccion_model import EstadoInspeccionModel

class Expediente_EstadoExpedienteModel(SQLModel, table=True):
    __tablename__ = "Expediente_EstadoExpediente"
    
    idRelacion: int = Field(default=None,primary_key=True)
    
    idExpediente: int = Field(foreign_key="Expediente.idExpediente", index=True)
    idCiclo: int = Field(foreign_key="Expediente_Ciclo.idCiclo", index=True)
    idEstadoExpediente: int = Field(foreign_key="EstadoExpediente.idEstadoExpediente", index=True)

    fechaCambioEstado: datetime = Field(sa_column=Column(DateTime, server_default=func.now()))

    observaciones: Optional[str] = Field(default=None, nullable=True)
    idInspector: Optional[int] = Field(default=None, foreign_key="Inspector.idInspector", nullable=True)
    idEstadoInspeccion: Optional[int] = Field(default=None, foreign_key="EstadoInspeccion.idEstadoInspeccion", nullable=True)

    idUsuario: int | None = Field(foreign_key="Usuario.idUsuario", nullable=False)

    # Relaciones con back_populates. Relacion N a N
    # Forward references (clases referenciadas como string)
    ciclo: Optional["Expediente_CicloModel"] = Relationship(back_populates="estados")
    expediente: Optional["ExpedienteModel"] = Relationship(back_populates="estados")
    estado: Optional["EstadoExpedienteModel"] = Relationship(back_populates="expedientes")
    usuario: Optional["UsuarioModel"] = Relationship()
    inspector: Optional["InspectorModel"] = Relationship()
    estado_inspeccion: Optional["EstadoInspeccionModel"] = Relationship()
        
    class Config:
        from_attributes = True   