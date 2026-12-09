from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import Column, DateTime, func, Date
from typing import Optional, List, TYPE_CHECKING
from datetime import datetime, date


if TYPE_CHECKING:
     from models.tipoExpediente_model import TipoExpedienteModel
     from models.expediente_tipoObra_model import Expediente_TipoObraModel
     from models.tipoPago_model import TipoPagoModel
     from models.expediente_estadoExpediente_model import Expediente_EstadoExpedienteModel
     from models.expediente_profesional_model import Expediente_ProfesionalModel
     from models.expediente_inspector_estadoInspeccion_model import Expediente_Inspector_EstadoInspeccionModel
     from models.expediente_propietario_model import Expediente_PropietarioModel
     from models.expediente_ciclo_model import Expediente_CicloModel
         
class ExpedienteModel(SQLModel, table=True):
    __tablename__ = "Expediente"
    
    idExpediente: int | None = Field(default=None, primary_key=True)
    idTipoExpediente: int | None = Field(..., foreign_key="TipoExpediente.idTipoExpediente")
    nroLegajo: int # 3 digitos, se reinicia con cada año 
    # El nro de expediente se forma con el nroEntrada + el anioMesa de Entrada
    nroExpediente: int #Se reinicia con cada año 
    anioExpediente: int #año en el que el expedeinte se crea = anioActual
    nroPermiso: int | None = Field(default=None, nullable=True) #Se reinicia con cada año. Puede ser que nunca se genere si no se asocia a tipo de obra 1 o 3 o 6
    anioPermiso: int | None = Field(default=None, nullable=True) #año en el que el expedeinte se crea = anioActual
    anioMesaEntrada: int 
    nroExpedienteMesaEntrada: str | None = Field(default=None, nullable=True)
    nroPartida: str | None = Field(default=None, nullable=True)
    catastroRafam: str | None = Field(default=None, nullable=True)
    sucesion: int | None = Field(default=None, nullable=True)
    observaciones: str | None = Field(default=None, nullable=True)
    
    idUsuarioCrear: int = Field(default=None, foreign_key="Usuario.idUsuario", nullable=False)
    idUsuarioModificar: int = Field(default=None, foreign_key="Usuario.idUsuario", nullable=False)
    
    fechaIngresoSistema: datetime = Field(sa_column=Column(DateTime, server_default=func.now()))
    fechaUltimaMod: datetime = Field(sa_column=Column(DateTime, server_default=func.now(), onupdate=func.now()))
   
    idTipoPago: int | None = Field(default=None, foreign_key="TipoPago.idTipoPago")
    
    tipoPago: Optional["TipoPagoModel"] = Relationship(back_populates="expedientes")

    fechaPagoContado: date | None = Field(
        default=None,
        sa_column=Column(Date, nullable=True)
    )

    cantCuotas: int | None = Field(default=None)
    
    fechaPagoPrimerCta: date | None = Field(
        default=None,
        sa_column=Column(Date, nullable=True)
    )

    fechaPagoUltimaCta: date | None = Field(
        default=None,
        sa_column=Column(Date, nullable=True)
    )

    boolHistorico: bool = Field(default=False)
    idInspector: int | None = Field(default=None, foreign_key="Inspector.idInspector")
    idEstadoInspeccion: int | None = Field(default=None, foreign_key="EstadoInspeccion.idEstadoInspeccion")
    
    #Realcion 1 a N (Con TipoExpediente)
    tipoExpediente: Optional["TipoExpedienteModel"] = Relationship(back_populates="expedientes")
    # Relación N a N (tabla intermedia Expediente_TipoObra)
    tipos: List["Expediente_TipoObraModel"] = Relationship(back_populates="expediente")
    ciclos: List["Expediente_CicloModel"] = Relationship(back_populates="expediente")
    # Relación N a N (tabla intermedia Expediente_EstadoExpediente)
    # Relación N a N (tabla intermedia Expediente_EstadoExpediente) aplico ordenamiente desc
    estados: List["Expediente_EstadoExpedienteModel"] = Relationship(back_populates="expediente",
        sa_relationship_kwargs={"order_by": "Expediente_EstadoExpedienteModel.fechaCambioEstado.desc()"}
    )
    # Relación N a N (tabla intermedia Expediente_Profesional)
    profesionales: List["Expediente_ProfesionalModel"] = Relationship(back_populates="expediente")
    # Relación N a N (tabla intermedia Expediente_Propietario)
    propietarios: List["Expediente_PropietarioModel"] = Relationship(back_populates="expediente")
    # Relación N a N (tabla intermedia Expediente_Inspector_EstadoInspeccion)
    estados_inspeccion: List["Expediente_Inspector_EstadoInspeccionModel"] = Relationship(back_populates="expediente")

    class Config:
        from_attributes = True       
       
