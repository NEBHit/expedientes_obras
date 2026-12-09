#Relacion N a N entre Expedeinte y Esatdo Expediente. 
#Esta relacion Guarda los distintos estados por los que pasa el Expediente y registra las fecha
from typing import Optional, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import Column, DateTime, func
from datetime import datetime

if TYPE_CHECKING:
    from models.expediente_model import ExpedienteModel
    from models.propietario_model import PropietarioModel
    
class Expediente_PropietarioModel(SQLModel, table=True):
    __tablename__ = "Expediente_Propietario"
    
    idExpedientePropietario: Optional[int] = Field(default=None,primary_key=True)
    idExpediente: int = Field(foreign_key="Expediente.idExpediente")
    idPropietario: int = Field(foreign_key="Propietario.idPropietario")
    figuraPpal: int | None = Field(default=1, nullable=True) 

    fechaInicio: Optional[datetime] = Field(default=None,sa_column=Column(DateTime, server_default=func.now()))
    fechaFin: Optional[datetime] = Field(default=None,sa_column=Column(DateTime, nullable=True))

    #Relaciones
    expediente: Optional["ExpedienteModel"] = Relationship(back_populates="propietarios")
    propietario: Optional["PropietarioModel"] = Relationship()

    class Config:
        from_attributes = True

