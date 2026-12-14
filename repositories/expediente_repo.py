from sqlmodel import Session, select, delete as sql_delete  #renombre la funcion delete paar que no exista conflicto con los delete de los repo

from models.expediente_model import ExpedienteModel
from models.expediente_estadoExpediente_model import Expediente_EstadoExpedienteModel
from models.propietario_model import PropietarioModel
from models.expediente_propietario_model import Expediente_PropietarioModel
from models.expediente_profesional_model import Expediente_ProfesionalModel
from models.expediente_tipoObra_model import Expediente_TipoObraModel
from models.profesional_model import ProfesionalModel
from models.estadoExpediente_model import EstadoExpedienteModel
from models.usuario_model import UsuarioModel
from models.expediente_ciclo_model import Expediente_CicloModel

from repositories import propietario_repo

from typing import List, Optional
from sqlalchemy.orm import selectinload
from datetime import datetime, time
from sqlalchemy import func, distinct

from sqlalchemy import cast, Integer

#Estado Expediente
ESTADO_A_INSPECCION = 4                  # "A INSPECCIÓN"
ESTADO_DERECHO_CONSTRUCCION_PAGO = 7     # "DERECHOS DE CONSTRUCCIÓN PAGOS"
ESTADO_EXPEDIENTE_FINALIZADO = 8         # "FINALIZADO" 

def get_by_idTipoExpediente(session: Session, id: int) -> List[ExpedienteModel]:
    return session.exec(select(ExpedienteModel)
                                .where(ExpedienteModel.idTipoExpediente == id)
                                ).all()

def get_by_idInpector(session: Session, id: int) -> List[ExpedienteModel]:
    return session.exec(select(ExpedienteModel)
                                .where(ExpedienteModel.idInspector == id)
                                ).all()  

def get_by_idProfesional(session: Session, id: int) -> List[ExpedienteModel]:
    return session.exec(
            select(Expediente_ProfesionalModel)
            .where(Expediente_ProfesionalModel.idProfesional == id)
        ).all()

def get_by_anioNroExpedienteMesaEntrada(session: Session, id:int, anio: int, nroExpMesaEntrada: int) -> List[ExpedienteModel]:
     
        if id > 0:
            stmt = (select(ExpedienteModel)
                        .join(
                            Expediente_EstadoExpedienteModel,
                            ExpedienteModel.idExpediente == Expediente_EstadoExpedienteModel.idExpediente
                        )
                        .where(
                            ExpedienteModel.idExpediente != id,
                            ExpedienteModel.anioMesaEntrada == anio,
                            ExpedienteModel.nroExpedienteMesaEntrada == nroExpMesaEntrada,
                        )
                    ) 
        else:     
            stmt = (select(ExpedienteModel)
                        .join(
                            Expediente_EstadoExpedienteModel,
                            ExpedienteModel.idExpediente == Expediente_EstadoExpedienteModel.idExpediente
                        )
                        .where(
                            ExpedienteModel.anioMesaEntrada == anio,
                            ExpedienteModel.nroExpedienteMesaEntrada == nroExpMesaEntrada
                        )
                    )
        
        return session.exec(stmt).all() 

def get_by_anioNroLegajo(session: Session, id:int, anio: int, nro: int) -> List[ExpedienteModel]:
        stmt = select(ExpedienteModel).where(
            ExpedienteModel.anioMesaEntrada == anio,
            ExpedienteModel.nroLegajo == nro,
        )
        if id > 0:
            stmt = stmt.where(ExpedienteModel.idExpediente != id)
        return session.exec(stmt).all()


def get_by_anioNroExpediente(session: Session, id:int, anio: int, nro: int) -> List[ExpedienteModel]:
        stmt = select(ExpedienteModel).where(
            ExpedienteModel.anioExpediente == anio,
            ExpedienteModel.nroExpediente == nro,
        )
        if id > 0:
            stmt = stmt.where(ExpedienteModel.idExpediente != id)
        return session.exec(stmt).all()


def get_by_nroPermiso(session: Session, id:int, anio: int, nro: int) -> List[ExpedienteModel]:
        stmt = select(ExpedienteModel).where(
            ExpedienteModel.anioPermiso == anio,
            ExpedienteModel.nroPermiso == nro,
        )
        if id > 0:
            stmt = stmt.where(ExpedienteModel.idExpediente != id)
        return session.exec(stmt).all()


# Funcion para generar el nro de legajo consecutivo por año (excluyendo históricos del cálculo de MAX)
def get_next_nro_legajo(session: Session, anio: int) -> int:
    max_nro = session.exec(
        select(func.coalesce(func.max(ExpedienteModel.nroLegajo), 0))
        .where(
            ExpedienteModel.anioMesaEntrada == anio,
            ExpedienteModel.boolHistorico == False
        )
        .with_for_update()
    ).first()

    usados_historicos = set(
        session.exec(
            select(ExpedienteModel.nroLegajo)
            .where(
                ExpedienteModel.anioMesaEntrada == anio,
                ExpedienteModel.boolHistorico == True,
                ExpedienteModel.nroLegajo.is_not(None)
            )
        ).all()
    )

    siguiente = max_nro + 1
    while siguiente in usados_historicos:
        siguiente += 1
    return siguiente


# Funcion para generar el nro de expediente consecutivo por año actual (excluyendo históricos del cálculo de MAX)
def get_next_nro_expediente(session: Session, anio: int) -> int:
    max_nro = session.exec(
        select(func.coalesce(func.max(ExpedienteModel.nroExpediente), 0))
        .where(
            ExpedienteModel.anioExpediente == anio,
            ExpedienteModel.boolHistorico == False
        )
        .with_for_update()
    ).first()

    usados_historicos = set(
        session.exec(
            select(ExpedienteModel.nroExpediente)
            .where(
                ExpedienteModel.anioExpediente == anio,
                ExpedienteModel.boolHistorico == True,
                ExpedienteModel.nroExpediente.is_not(None)
            )
        ).all()
    )

    siguiente = max_nro + 1
    while siguiente in usados_historicos:
        siguiente += 1
    return siguiente


# Funcion para generar el nro de permiso consecutivo por año actual (excluyendo históricos del cálculo de MAX)
def get_next_nro_permiso(session: Session, anio: int) -> int:
    max_nro = session.exec(
        select(func.coalesce(func.max(ExpedienteModel.nroPermiso), 0))
        .where(
            ExpedienteModel.anioPermiso == anio,
            ExpedienteModel.boolHistorico == False
        )
        .with_for_update()
    ).first()

    usados_historicos = set(
        session.exec(
            select(ExpedienteModel.nroPermiso)
            .where(
                ExpedienteModel.anioPermiso == anio,
                ExpedienteModel.boolHistorico == True,
                ExpedienteModel.nroPermiso.is_not(None)
            )
        ).all()
    )

    siguiente = max_nro + 1
    while siguiente in usados_historicos:
        siguiente += 1
    return siguiente

def get_all(session: Session) -> List[ExpedienteModel]:
    return session.exec(select(ExpedienteModel)
                                .options(
                                    # -----------------------------------------
                                    # Tipo de Expediente
                                    # -----------------------------------------
                                    selectinload(ExpedienteModel.tipoExpediente),

                                    # -----------------------------------------
                                    # Ciclos
                                    # -----------------------------------------
                                    selectinload(ExpedienteModel.ciclos)
                                        .selectinload(Expediente_CicloModel.estados)
                                        .selectinload(Expediente_EstadoExpedienteModel.estado),

                                    selectinload(ExpedienteModel.ciclos)
                                        .selectinload(Expediente_CicloModel.tipos)
                                        .selectinload(Expediente_TipoObraModel.tipos),
                                   
                                    # -----------------------------------------
                                    # Propietarios
                                    # -----------------------------------------
                                    selectinload(ExpedienteModel.propietarios)
                                        .selectinload(Expediente_PropietarioModel.propietario),

                                    # -----------------------------------------
                                    # Profesionales
                                    # -----------------------------------------
                                    selectinload(ExpedienteModel.profesionales)
                                        .selectinload(Expediente_ProfesionalModel.profesional)
                                     
                                )
                                .order_by(ExpedienteModel.fechaIngresoSistema)
                                ).all()

def get_by_id(session: Session, id: int) -> Optional[ExpedienteModel]:
    return session.get(ExpedienteModel , id)

def get_by_idTipoExpediente(session: Session, id: int) ->  ExpedienteModel:
    return session.exec(select(ExpedienteModel).where(ExpedienteModel.idTipoExpediente == id)).first()

def get_by_idEstadoInspeccion(session: Session, id: int) ->  ExpedienteModel:
    return session.exec(select(ExpedienteModel).where(ExpedienteModel.idEstadoInspeccion== id)).first()

def get_propietarios(session: Session, idExpediente: int):
        # 1) Buscar relaciones en la tabla intermedia.
        #    Las relaciones N a N no tienen definido repositorios, por lo tanto se tira la consultan directamente
        #Solo trae los que no estan dados de baja logica
        stmt = (
                select(PropietarioModel, Expediente_PropietarioModel.figuraPpal)
                    .join(Expediente_PropietarioModel,
                        PropietarioModel.idPropietario == Expediente_PropietarioModel.idPropietario)
                    .where(Expediente_PropietarioModel.idExpediente == idExpediente,
                           Expediente_PropietarioModel.fechaFin.is_(None))
                )

        resultados = session.exec(stmt).all()

        lista = []

        #Armo la lista con los valores concatenados del Profesional mas lo de la relacion
        for prop, figuraPpal in resultados:
            lista.append({
                "idPropietario": prop.idPropietario,
                "cuil_cuit": prop.cuil_cuit,
                "nombre": prop.nombre,
                "apellido": prop.apellido,
                "calle": prop.calle,
                "nroCalle": prop.nroCalle,
                "nroDpto": prop.nroDpto,
                "areaCelular": prop.areaCelular,
                "nroCelular": prop.nroCelular,
                "email": prop.email,
                "ppal": figuraPpal
            })
        
        return lista

def get_profesionales(session: Session, idExpediente: int):
    # 1) Buscar relaciones en la tabla intermedia.
    #    Las relaciones N a N no tienen definido repositorios, por lo tanto se tira la consultan directamente
    #Solo trae los que no estan dados de baja logica
    stmt = (
            select(ProfesionalModel, Expediente_ProfesionalModel.contactoPpal)
                    .join(Expediente_ProfesionalModel,
                            ProfesionalModel.idProfesional == Expediente_ProfesionalModel.idProfesional)
                    .where(Expediente_ProfesionalModel.idExpediente == idExpediente,
                           Expediente_ProfesionalModel.fechaFin.is_(None))
            )

    resultados = session.exec(stmt).all()

    lista = []
    
    #Armo la lista con los valores concatenados del Profesional mas lo de la relacion
    for prof, contactoPpal in resultados:
         lista.append({
            "idProfesional": prof.idProfesional,
            "nombre": prof.nombre,
            "apellido": prof.apellido,
            "matricula": prof.matricula,
            "contactoPpal": contactoPpal,
            "email": prof.email
        })

    return lista

def get_estados(session: Session, idExpediente: int, idCiclo: int):
    # Buscar relaciones en la tabla intermedia con sus detalles asociados (inspector, estado de inspección, observaciones)
    stmt = (
        select(Expediente_EstadoExpedienteModel)
        .options(
            selectinload(Expediente_EstadoExpedienteModel.estado),
            selectinload(Expediente_EstadoExpedienteModel.usuario),
            selectinload(Expediente_EstadoExpedienteModel.inspector),
            selectinload(Expediente_EstadoExpedienteModel.estado_inspeccion),
        )
        .where(
            Expediente_EstadoExpedienteModel.idExpediente == idExpediente,
            Expediente_EstadoExpedienteModel.idCiclo == idCiclo
        )
        .order_by(
            Expediente_EstadoExpedienteModel.fechaCambioEstado.desc()
        )
    )

    resultados = session.exec(stmt).all()

    lista = []

    for rel in resultados:
        inspector_nombre = (
            f"{rel.inspector.apellido}, {rel.inspector.nombre}"
            if rel.inspector else None
        )
        estado_insp_nombre = (
            rel.estado_inspeccion.nombre
            if rel.estado_inspeccion else None
        )
        obs = rel.observaciones.strip() if rel.observaciones and rel.observaciones.strip() else None

        lista.append({
            "idRelacion": rel.idRelacion,
            "idEstadoExpediente": rel.idEstadoExpediente,
            "nombre": rel.estado.nombre if rel.estado else "",
            "fecha": rel.fechaCambioEstado.strftime('%Y-%m-%d %H:%M:%S') if rel.fechaCambioEstado else "",
            "usuario": rel.usuario.usuario if rel.usuario else "",
            "observaciones": obs,
            "inspector": inspector_nombre,
            "estadoInspeccion": estado_insp_nombre,
            "tieneDetalle": bool(obs or inspector_nombre or estado_insp_nombre)
        })

    return lista

def get_propietarios_historial(session: Session, idExpediente: int):
    stmt = (
        select(Expediente_PropietarioModel)
        .options(selectinload(Expediente_PropietarioModel.propietario))
        .where(Expediente_PropietarioModel.idExpediente == idExpediente)
        .order_by(Expediente_PropietarioModel.fechaInicio.asc())
    )
    return session.exec(stmt).all()

def get_profesionales_historial(session: Session, idExpediente: int):
    stmt = (
        select(Expediente_ProfesionalModel)
        .options(selectinload(Expediente_ProfesionalModel.profesional))
        .where(Expediente_ProfesionalModel.idExpediente == idExpediente)
        .order_by(Expediente_ProfesionalModel.fechaInicio.asc())
    )
    return session.exec(stmt).all()

def get_ciclos_expediente(session: Session, idExpediente: int):
    # 1) Buscar los ciclos del expediente con usuario de archivo, tipo de pago y tipos de obra.
    stmt = (
        select(Expediente_CicloModel)
        .options(
            selectinload(Expediente_CicloModel.usuario_archivo),
            selectinload(Expediente_CicloModel.tipo_pago),
            selectinload(Expediente_CicloModel.tipos).selectinload(Expediente_TipoObraModel.tipos),
        )
        .where(
            Expediente_CicloModel.idExpediente == idExpediente
        )
        .order_by(
            Expediente_CicloModel.nroCiclo.asc()
        )
    )

    return session.exec(stmt).all()
    
#Funcion que retorna el ultimo ciclo actual del expediente cuya fecha de fin es null, caso contrario retorna null
def obtener_ciclo_actual(session: Session, idExpediente: int):
    return session.exec(
        select(Expediente_CicloModel)
        .where(
            Expediente_CicloModel.idExpediente == idExpediente,
            Expediente_CicloModel.fechaFin.is_(None)
        )
        .order_by(
            Expediente_CicloModel.nroCiclo.desc()
        )
    ).first()  

#Funcion que retorna el ultimo ciclo actual del expediente
def obtener_ultimo_ciclo(session: Session, idExpediente: int):
    return session.exec(
        select(Expediente_CicloModel)
        .where(
            Expediente_CicloModel.idExpediente == idExpediente
        )
        .order_by(
            Expediente_CicloModel.nroCiclo.desc()
        )
    ).first()

def archivar_ciclo_actual(session: Session, idExpediente: int, idUsuario: int, observacion: Optional[str] = None):
    try:
        expediente = get_by_id(session, idExpediente)
        if not expediente:
            return "noExiste"

        ultimo_ciclo = obtener_ultimo_ciclo(session, idExpediente)
        if not ultimo_ciclo:
            return "sinCiclo"

        if ultimo_ciclo.fechaFin is None:
            return "cicloNoFinalizado"

        if ultimo_ciclo.fechaArchivo is not None and ultimo_ciclo.fechaRecuperacion is None:
            return "yaArchivado"

        ahora = datetime.now()
        obs_limpia = observacion.strip() if observacion and observacion.strip() else None

        ultimo_ciclo.fechaArchivo = ahora
        ultimo_ciclo.observacionArchivo = obs_limpia
        ultimo_ciclo.idUsuarioArchivo = idUsuario
        ultimo_ciclo.fechaRecuperacion = None

        expediente.idUsuarioModificar = idUsuario
        expediente.fechaUltimaMod = ahora

        session.add(ultimo_ciclo)
        session.add(expediente)
        session.commit()
        session.refresh(ultimo_ciclo)

        return ultimo_ciclo

    except Exception as e:
        session.rollback()
        print("Error en archivar_ciclo_actual:", e)
        raise

def obtener_expediente_tiposObras_actuales(session: Session, idExpediente: int, idCicloActual: int):
    return session.exec(
                    select(Expediente_TipoObraModel).where(
                        (Expediente_TipoObraModel.idExpediente == idExpediente) &
                        (Expediente_TipoObraModel.idCiclo == idCicloActual)
                    )
                ).all()  

def create_expediente_completo(session: Session, expediente : ExpedienteModel, idEstadoExpediente:int, lista_tiposObras: list, propietarios : list[dict], expedientesProfesionales : list[dict]) -> ExpedienteModel :
    #Crea un expediente completo, es decir, agrega las relaciones con estadoExpedeinte, propietariosExpedientes y ProfesionalesExpedientes

    # ============================================================
    # CREAR EXPEDIENTE
    # ============================================================    
    session.add(expediente)
    session.flush()  # OBTENER el id sin hacer commit

    # ============================================================
    # CREAR CICLO con nroCiclo por defecto 1
    # ============================================================
    nuevo_ciclo = Expediente_CicloModel(
        idExpediente=expediente.idExpediente,
        nroCiclo=1,
        fechaInicio=datetime.now(),
        motivo="Ciclo inicial",
        idTipoPago=expediente.idTipoPago,
        fechaPagoContado=expediente.fechaPagoContado,
        cantCuotas=expediente.cantCuotas,
        fechaPagoPrimerCta=expediente.fechaPagoPrimerCta,
        fechaPagoUltimaCta=expediente.fechaPagoUltimaCta
    )
    session.add(nuevo_ciclo)
    session.flush()  # Obtener idCiclo

    idCiclo = nuevo_ciclo.idCiclo
  
    # ============================================================
    # REGISTRAR ESTADO INICIAL
    # ============================================================
    obs_inicial = expediente.observaciones.strip() if expediente.observaciones and expediente.observaciones.strip() else None
    nuevo_estado = Expediente_EstadoExpedienteModel(
        idExpediente=expediente.idExpediente,
        idCiclo=idCiclo,
        idEstadoExpediente = idEstadoExpediente, 
        fechaCambioEstado= datetime.now(),
        observaciones=obs_inicial,
        idInspector=expediente.idInspector,
        idEstadoInspeccion=expediente.idEstadoInspeccion,
        idUsuario=expediente.idUsuarioCrear
    )
    session.add(nuevo_estado)

    # ============================================================
    # REGISTRAR TIPOS DE OBRA
    # ============================================================
    for tipo in lista_tiposObras:
        nuevo_tipo = Expediente_TipoObraModel(
            idExpediente=expediente.idExpediente,
            idCiclo=idCiclo,
            idTipoObra=int(tipo),
            fechaAsignacion= datetime.now()
        )
        session.add(nuevo_tipo)

    # ============================================================
    # CREAR PROPIETARIOS 
    # ============================================================
    for p_dict in propietarios:

        p = p_dict["propietario"]
        figuraPpal = p_dict["figuraPpal"]
        # Buscar si ya existe un propietario con ese CUIL. sI EXISTE SOLO SE ACTUALIZAN LOS DATOS. A ESTA ALTURA SE VERIFICO QUE EL APELLIDO COINCIDE.
        cuil = p.cuil_cuit
        existing_propietario = session.exec(select(PropietarioModel).where(PropietarioModel.cuil_cuit == cuil)).first()

        if existing_propietario is None:
            #Registrar nuevo Propietario
            nuevo_propietario = PropietarioModel(
                cuil_cuit=p.cuil_cuit,
                nombre=p.nombre,
                apellido=p.apellido,
                calle=p.calle,
                nroCalle=p.nroCalle,
                piso=p.piso,
                nroDpto=p.nroDpto,
                areaCelular=p.areaCelular,
                nroCelular=p.nroCelular,
                email=p.email,
                idUsuarioCrear=expediente.idUsuarioCrear
            )
            session.add(nuevo_propietario)
            session.flush()  # OBTENER el id sin hacer commit
            prop_id = nuevo_propietario.idPropietario
        else: 
           # Actualizar propietario existente
            existing_propietario.nombre = p.nombre
            existing_propietario.calle = p.calle
            existing_propietario.nroCalle = p.nroCalle
            existing_propietario.piso = p.piso
            existing_propietario.nroDpto = p.nroDpto
            existing_propietario.areaCelular = p.areaCelular 
            existing_propietario.nroCelular = p.nroCelular 
            existing_propietario.email = p.email
            
            prop_id = existing_propietario.idPropietario       
            
        # ========================================================
        # RELACIÓN EXPEDIENTE - PROPIETARIO
        # ========================================================
        nuevo_ExpProp = Expediente_PropietarioModel(
            idExpediente=expediente.idExpediente,
            idCiclo=idCiclo,
            idPropietario=prop_id,
            figuraPpal=figuraPpal,
            fechaInicio=datetime.now(),
            fechaFin=None
        )
        # Asociar propietarios al expediente (relación N a N)
        session.add(nuevo_ExpProp)

    # ============================================================
    # RELACIÓN EXPEDIENTE - PROFESIONAL
    # ============================================================
    for p in expedientesProfesionales:
        nuevo_ExpProf = Expediente_ProfesionalModel(
            idExpediente=expediente.idExpediente,
            idCiclo=idCiclo,
            idProfesional=p.idProfesional,
            contactoPpal=p.contactoPpal,
            fechaInicio=datetime.now(),
            fechaFin=None
        )
        # Asociar propietarios al expediente (relación N a N)
        session.add(nuevo_ExpProf)

    # ============================================================
    # GUARDAR TODO
    # ============================================================            
    session.commit()
    
    return "exito" 

# Agregar expediente histórico
# Se crea el expediente.
# Se crea su ciclo 1.
# Se cargan las relaciones y los estados históricos.
# Miramos la lista de estados que vino con ese histórico.
# Si entre esos estados existe FINALIZADO, entonces:
#    fechaFin del ciclo = fecha del estado FINALIZADO.
# Si no existe FINALIZADO:
#   fechaFin = NULL
# el ciclo queda abierto y el expediente sigue en trámite.
def create_expediente_historico(session: Session, expediente : ExpedienteModel, lista_estados: list[int], lista_tiposObras: list[int], propietarios : list[dict], expedientesProfesionales : list[dict]) -> ExpedienteModel :
    try:
        #Crea un expediente completo, es decir, agrega las relaciones con estadoExpedeinte, propietariosExpedientes y ProfesionalesExpedientes
        session.add(expediente)
        session.flush()  # OBTENER el id sin hacer commit

        # ============================================================
        # CREAR CICLO con nroCiclo por defecto 1
        # ============================================================
        nuevo_ciclo = Expediente_CicloModel(
            idExpediente=expediente.idExpediente,
            nroCiclo=1,
            fechaInicio=datetime.now(),
            motivo="Ciclo inicial",
            idTipoPago=expediente.idTipoPago,
            fechaPagoContado=expediente.fechaPagoContado,
            cantCuotas=expediente.cantCuotas,
            fechaPagoPrimerCta=expediente.fechaPagoPrimerCta,
            fechaPagoUltimaCta=expediente.fechaPagoUltimaCta
        )
        session.add(nuevo_ciclo)
        session.flush()  # Obtener idCiclo
    
        idCiclo = nuevo_ciclo.idCiclo

        esta_finalizado = False
        obs_hist = expediente.observaciones.strip() if expediente.observaciones and expediente.observaciones.strip() else None

        # REGISTRAR ESTADOS DEL EXPEDIENTE  
        for idx, estado in enumerate(lista_estados):
            estado_int = int(estado)
            es_ultimo = idx == len(lista_estados) - 1
            nuevo_estado = Expediente_EstadoExpedienteModel(
                idExpediente=expediente.idExpediente,
                idCiclo=idCiclo,
                idEstadoExpediente=estado_int,
                fechaCambioEstado=datetime.now(),
                observaciones=obs_hist if es_ultimo else None,
                idInspector=expediente.idInspector if estado_int == ESTADO_A_INSPECCION else None,
                idEstadoInspeccion=expediente.idEstadoInspeccion if estado_int == ESTADO_A_INSPECCION else None,
                idUsuario=expediente.idUsuarioCrear
            )
            session.add(nuevo_estado)

            # Verificar si el expediente histórico ya está finalizado
            if estado_int == ESTADO_EXPEDIENTE_FINALIZADO:
                esta_finalizado = True

        # Si el histórico contiene FINALIZADO, cerrar el ciclo
        if esta_finalizado:
            nuevo_ciclo.fechaFin = datetime.now()    

        # REGISTRAR TIPOS DE OBRA  
        for tipo in lista_tiposObras:
            nuevo_tipo = Expediente_TipoObraModel(
                idExpediente=expediente.idExpediente,
                idCiclo=idCiclo,
                idTipoObra=int(tipo),
                fechaAsignacion= datetime.now()
            )
            session.add(nuevo_tipo)

        # ============================================================
        # CREAR PROPIETARIOS 
        # ============================================================
        for p_dict in propietarios:

            p = p_dict["propietario"]
            figuraPpal = p_dict["figuraPpal"]
            # Buscar si ya existe un propietario con ese CUIL. sI EXISTE SOLO SE ACTUALIZAN LOS DATOS. A ESTA ALTURA SE VERIFICO QUE EL APELLIDO COINCIDE.
            cuil = p.cuil_cuit
            existing_propietario = session.exec(select(PropietarioModel).where(PropietarioModel.cuil_cuit == cuil)).first()

            if existing_propietario is None:
                #Registrar nuevo Propietario
                nuevo_propietario = PropietarioModel(
                    cuil_cuit=p.cuil_cuit,
                    nombre=p.nombre,
                    apellido=p.apellido,
                    calle=p.calle,
                    nroCalle=p.nroCalle,
                    piso=p.piso,
                    nroDpto=p.nroDpto,
                    areaCelular=p.areaCelular,
                    nroCelular=p.nroCelular,
                    email=p.email,
                    idUsuarioCrear=expediente.idUsuarioCrear
                )
                session.add(nuevo_propietario)
                session.flush()  # OBTENER el id sin hacer commit
                prop_id = nuevo_propietario.idPropietario
            else: 
            # Actualizar propietario existente
                existing_propietario.nombre = p.nombre
                existing_propietario.calle = p.calle
                existing_propietario.nroCalle = p.nroCalle
                existing_propietario.piso = p.piso
                existing_propietario.nroDpto = p.nroDpto
                existing_propietario.areaCelular = p.areaCelular 
                existing_propietario.nroCelular = p.nroCelular 
                existing_propietario.email = p.email
                
                prop_id = existing_propietario.idPropietario       
                
            # ========================================================
            # RELACIÓN EXPEDIENTE - PROPIETARIO
            # ========================================================
            nuevo_ExpProp = Expediente_PropietarioModel(
                idExpediente=expediente.idExpediente,
                idCiclo=idCiclo,
                idPropietario=prop_id,
                figuraPpal=figuraPpal,
                fechaInicio=datetime.now(),
                fechaFin=None
            )
            # Asociar propietarios al expediente (relación N a N)
            session.add(nuevo_ExpProp)

        # ============================================================
        # RELACIÓN EXPEDIENTE - PROFESIONAL
        # ============================================================
        for p in expedientesProfesionales:
            nuevo_ExpProf = Expediente_ProfesionalModel(
                idExpediente=expediente.idExpediente,
                idCiclo=idCiclo,
                idProfesional=p.idProfesional,
                contactoPpal=p.contactoPpal,
                fechaInicio=datetime.now(),
                fechaFin=None
            )
            # Asociar propietarios al expediente (relación N a N)
            session.add(nuevo_ExpProf)
                    
        session.commit()
        
        return "exito" 
    except Exception:
        session.rollback()
        raise

#=================================================================================
# INICIO Update
# Incluye:
#   1 - Update de Expediente actual
#   2 - Update de Expediente finalizado (reactivar con nuevo ciclo) 
#=================================================================================
def update(session: Session, expediente : ExpedienteModel, tipos_obras: set[int], idEstadoExpediente:int,idEstadoExpedienteNuevo:int, propietarios : list[dict], profesionales : list[dict], propietarios_eliminados: list[dict], profesionales_eliminados: list[dict]) -> ExpedienteModel:
    try:
        session.add(expediente)

        # ==========================================================
        # BUSCAR EL CICLO ACTUAL DEL EXPEDIENTE
        # ==========================================================
        ciclo_actual = obtener_ciclo_actual(
            session,
            expediente.idExpediente
        )

        if not ciclo_actual:
            raise Exception("El expediente no tiene un ciclo activo")

        idCicloActual = ciclo_actual.idCiclo

        # ==========================================================
        # ESTADO DEL EXPEDIENTE
        # ==========================================================
        es_finalizacion = (
            idEstadoExpediente != ESTADO_EXPEDIENTE_FINALIZADO
            and idEstadoExpedienteNuevo == ESTADO_EXPEDIENTE_FINALIZADO
        )

        # ----------------------------------------------------------
        # CERRAR CICLO SI EL NUEVO ESTADO ES FINALIZADO
        # ----------------------------------------------------------
        if es_finalizacion:
            ciclo_actual.fechaFin = datetime.now()

        # ----------------------------------------------------------
        # GUARDAR / ACTUALIZAR FORMA DE PAGO EN EL CICLO ACTUAL
        # ----------------------------------------------------------
        if (
            idEstadoExpedienteNuevo == ESTADO_DERECHO_CONSTRUCCION_PAGO
            or expediente.idTipoPago is not None
            or expediente.fechaPagoContado is not None
            or expediente.cantCuotas is not None
            or expediente.fechaPagoPrimerCta is not None
            or expediente.fechaPagoUltimaCta is not None
        ):
            ciclo_actual.idTipoPago = expediente.idTipoPago
            ciclo_actual.fechaPagoContado = expediente.fechaPagoContado
            ciclo_actual.cantCuotas = expediente.cantCuotas
            ciclo_actual.fechaPagoPrimerCta = expediente.fechaPagoPrimerCta
            ciclo_actual.fechaPagoUltimaCta = expediente.fechaPagoUltimaCta
            session.add(ciclo_actual)

        # ----------------------------------------------------------
        # REGISTRAR NUEVO ESTADO SI CAMBIÓ (O ACTUALIZAR DETALLE DEL ACTUAL)
        # ----------------------------------------------------------
        obs_estado = expediente.observaciones.strip() if expediente.observaciones and expediente.observaciones.strip() else None

        if idEstadoExpediente != idEstadoExpedienteNuevo:
            nuevo_estado = Expediente_EstadoExpedienteModel(
                idExpediente=expediente.idExpediente,
                idEstadoExpediente=idEstadoExpedienteNuevo,
                fechaCambioEstado=datetime.now(),
                observaciones=obs_estado,
                idInspector=expediente.idInspector,
                idEstadoInspeccion=expediente.idEstadoInspeccion,
                idUsuario=expediente.idUsuarioModificar,
                idCiclo=idCicloActual
            )

            session.add(nuevo_estado)
        else:
            ultimo_estado_ciclo = session.exec(
                select(Expediente_EstadoExpedienteModel)
                .where(
                    Expediente_EstadoExpedienteModel.idExpediente == expediente.idExpediente,
                    Expediente_EstadoExpedienteModel.idCiclo == idCicloActual
                )
                .order_by(Expediente_EstadoExpedienteModel.fechaCambioEstado.desc())
            ).first()

            if ultimo_estado_ciclo:
                if obs_estado is not None:
                    ultimo_estado_ciclo.observaciones = obs_estado
                if expediente.idInspector is not None:
                    ultimo_estado_ciclo.idInspector = expediente.idInspector
                if expediente.idEstadoInspeccion is not None:
                    ultimo_estado_ciclo.idEstadoInspeccion = expediente.idEstadoInspeccion
                session.add(ultimo_estado_ciclo)

        # ==========================================================
        # TIPOS DE OBRA DEL CICLO ACTUAL
        # ==========================================================
        relaciones_tipos_actuales = obtener_expediente_tiposObras_actuales(
            session,
            expediente.idExpediente,
            idCicloActual
        )

        tipos_obrasActuales = {
            relacion.idTipoObra
            for relacion in relaciones_tipos_actuales
        }

        # Tipos agregados
        tipos_agregados = tipos_obras - tipos_obrasActuales

        # Tipos eliminados
        tipos_eliminados = tipos_obrasActuales - tipos_obras

        # ----------------------------------------------------------
        # ELIMINAR TIPOS QUE YA NO ESTÁN SELECCIONADOS
        # ----------------------------------------------------------
        for relacion in relaciones_tipos_actuales:
            if relacion.idTipoObra in tipos_eliminados:
                session.delete(relacion)

        # ----------------------------------------------------------
        # AGREGAR TIPOS NUEVOS
        # ----------------------------------------------------------
        for idTipoObra in tipos_agregados:
            nueva_relacion = Expediente_TipoObraModel(
                idExpediente=expediente.idExpediente,
                idTipoObra=idTipoObra,
                fechaAsignacion=datetime.now(),
                idCiclo=idCicloActual
            )

            session.add(nueva_relacion)

        # ==========================================================
        # PROPIETARIOS
        # ==========================================================
        procesarPropietariosCompleto(
            session,
            expediente.idExpediente,
            propietarios,
            propietarios_eliminados
        )

        # ==========================================================
        # PROFESIONALES
        # ==========================================================
        procesarProfesionalesCompleto(
            session,
            expediente.idExpediente,
            profesionales,
            profesionales_eliminados
        )

        # ==========================================================
        # GUARDAR TODO
        # ==========================================================
        session.commit()
        session.refresh(expediente)

        return "exito"

    except Exception:
        session.rollback()
        raise


def reactivar(session: Session, expediente_update: ExpedienteModel,  idEstadoExpedienteNuevo: int, tipos_obras: set[int], propietarios: list[dict], profesionales: list[dict], propietarios_eliminados: list[dict], profesionales_eliminados: list[dict]) -> ExpedienteModel:
    try:
        # ==========================================================
        # BUSCAR EXPEDIENTE
        # ==========================================================
        expediente = get_by_id(session, expediente_update.idExpediente)

        if not expediente:
            return "noExiste"

        # ==========================================================
        # OBTENER ÚLTIMO CICLO
        # ==========================================================
        ultimo_ciclo = obtener_ultimo_ciclo(session, expediente.idExpediente)

        if not ultimo_ciclo:
            raise Exception(
                "El expediente no tiene ciclos registrados"
            )

        # El último ciclo debe estar finalizado
        if ultimo_ciclo.fechaFin is None:
            raise Exception(
                "No se puede reactivar un ciclo que no está finalizado"
            )

        fecha_reactivacion = datetime.now()

        # Si el último ciclo estaba archivado, registrar su recuperación automática
        if ultimo_ciclo.fechaArchivo is not None and ultimo_ciclo.fechaRecuperacion is None:
            ultimo_ciclo.fechaRecuperacion = fecha_reactivacion
            session.add(ultimo_ciclo)

        # ==========================================================
        # ACTUALIZAR DATOS MODIFICABLES DEL EXPEDIENTE
        # ==========================================================
        expediente.idTipoPago = expediente_update.idTipoPago
        expediente.fechaPagoContado = expediente_update.fechaPagoContado
        expediente.cantCuotas = expediente_update.cantCuotas
        expediente.fechaPagoPrimerCta = expediente_update.fechaPagoPrimerCta
        expediente.fechaPagoUltimaCta = expediente_update.fechaPagoUltimaCta
        expediente.idInspector = expediente_update.idInspector
        expediente.idEstadoInspeccion = expediente_update.idEstadoInspeccion
        expediente.observaciones = expediente_update.observaciones
        expediente.idUsuarioModificar = expediente_update.idUsuarioModificar
        expediente.fechaUltimaMod = fecha_reactivacion

        session.add(expediente)

        # ==========================================================
        # CREAR NUEVO CICLO
        # ==========================================================
        nuevo_ciclo = Expediente_CicloModel(
            idExpediente=expediente.idExpediente,
            nroCiclo=ultimo_ciclo.nroCiclo + 1,
            fechaInicio=fecha_reactivacion,
            fechaFin=None,
            motivo="Reactivación del expediente",
            idTipoPago=expediente_update.idTipoPago,
            fechaPagoContado=expediente_update.fechaPagoContado,
            cantCuotas=expediente_update.cantCuotas,
            fechaPagoPrimerCta=expediente_update.fechaPagoPrimerCta,
            fechaPagoUltimaCta=expediente_update.fechaPagoUltimaCta
        )

        session.add(nuevo_ciclo)

        # Necesitamos el idCiclo generado
        session.flush()

        idCicloNuevo = nuevo_ciclo.idCiclo

        # ==========================================================
        # CREAR NUEVO ESTADO PARA EL NUEVO CICLO
        # ==========================================================
        obs_react = expediente_update.observaciones.strip() if expediente_update.observaciones and expediente_update.observaciones.strip() else None
        nuevo_estado = Expediente_EstadoExpedienteModel(
            idExpediente=expediente.idExpediente,
            idEstadoExpediente=idEstadoExpedienteNuevo,
            fechaCambioEstado=fecha_reactivacion,
            observaciones=obs_react,
            idInspector=expediente_update.idInspector,
            idEstadoInspeccion=expediente_update.idEstadoInspeccion,
            idUsuario=expediente_update.idUsuarioModificar,
            idCiclo=idCicloNuevo
        )

        session.add(nuevo_estado)

        # ==========================================================
        # CREAR TIPOS DE OBRA PARA EL NUEVO CICLO
        # ==========================================================
        for idTipoObra in tipos_obras:
            nueva_relacion = Expediente_TipoObraModel(
                idExpediente=expediente.idExpediente,
                idTipoObra=idTipoObra,
                fechaAsignacion=fecha_reactivacion,
                idCiclo=idCicloNuevo
            )

            session.add(nueva_relacion)

        # ==========================================================
        # PROPIETARIOS
        # ==========================================================
        procesarPropietariosCompleto(
            session,
            expediente.idExpediente,
            propietarios,
            propietarios_eliminados
        )

        # ==========================================================
        # PROFESIONALES
        # ==========================================================
        procesarProfesionalesCompleto(
            session,
            expediente.idExpediente,
            profesionales,
            profesionales_eliminados
        )

        # ==========================================================
        # GUARDAR TODO
        # ==========================================================
        session.commit()
        session.refresh(expediente)

        return "exito"

    except Exception:
        session.rollback()
        raise

# ======================================================================
# PROPIETARIOS
# ======================================================================
# propietarios: contiene los propietarios que siguen vigentes en el expediente.
# propietarios_eliminados: contiene las bajas solicitadas desde el modal(FISICO/CAMBIO_TITULARIDAD)
# Regla:
#   - FISICO -> eliminar físicamente la relación Expediente_Propietario
#   - CAMBIO_TITULARIDAD -> fechaFin = ahora
#   - propietario vigente -> mantener relación y actualizar datos
#   - propietario nuevo -> crear relación nueva
# IMPORTANTE:
#   Nunca eliminar el PropietarioModel.
#   Solo modificar/eliminar la relación con el expediente.
# ======================================================================
def procesarPropietariosCompleto(session: Session, idExpediente : int, propietarios : list[dict],propietarios_eliminados: list[dict]) -> None:
    fecha_fin = datetime.now()

    # ----------------------------------------------------------------------
    # 1) Obtener relaciones actualmente activas
    # ----------------------------------------------------------------------
    relaciones_propietarios_activas = session.exec(
        select(Expediente_PropietarioModel).where(
            (Expediente_PropietarioModel.idExpediente == idExpediente) &
            (Expediente_PropietarioModel.fechaFin.is_(None))
        )
    ).all()

    # ----------------------------------------------------------------------
    # 2) Procesar lista de eliminados enviada desde el frontend
    # ----------------------------------------------------------------------
    ids_propietarios_fisicos = set()
    ids_propietarios_baja_logica = set()

    for eliminado in propietarios_eliminados:
        id_propietario = eliminado.get("idPropietario")
        tipo_borrado = eliminado.get("tipoBorrado")

        if not id_propietario:
            continue

        if tipo_borrado == "FISICO":
            ids_propietarios_fisicos.add(int(id_propietario))
        elif tipo_borrado == "CAMBIO_TITULARIDAD":
            ids_propietarios_baja_logica.add(int(id_propietario))

    # ----------------------------------------------------------------------
    # 3) Procesar BAJAS FÍSICAS
    # ----------------------------------------------------------------------
    # La persona fue cargada por error.
    # Eliminamos solamente la relación con este expediente.
    # El PropietarioModel permanece en la base.
    # ----------------------------------------------------------------------
    for relacion in relaciones_propietarios_activas:
        if relacion.idPropietario in ids_propietarios_fisicos:
            session.delete(relacion)

    # ----------------------------------------------------------------------
    # 4) Procesar BAJAS LÓGICAS
    # ----------------------------------------------------------------------
    # El propietario deja de ser titular.
    # Conservamos la relación histórica colocando fechaFin.
    # ----------------------------------------------------------------------
    for relacion in relaciones_propietarios_activas:
        if relacion.idPropietario in ids_propietarios_baja_logica:
            relacion.fechaFin = fecha_fin

    # ----------------------------------------------------------------------
    # 5) Procesar propietarios que vienen del formulario
    # ----------------------------------------------------------------------
    # Acá solamente procesamos los que siguen vigentes.
    #
    # Un propietario marcado como CAMBIO_TITULARIDAD sigue apareciendo
    # visualmente en el formulario, pero NO debe volver a quedar activo.
    # ----------------------------------------------------------------------
    ids_propietarios_vigentes = set()

    for p in propietarios:
        prop = p["propietario"]

        # --------------------------------------------------------------
        # Buscar propietario por CUIL/CUIT
        # --------------------------------------------------------------
        existing_propietario = propietario_repo.get_by_cuit(
            session,
            prop.cuil_cuit
        )

        if existing_propietario is None:
            # ----------------------------------------------------------
            # Propietario nuevo
            # ----------------------------------------------------------
            nuevo_propietario = PropietarioModel(
                cuil_cuit=prop.cuil_cuit,
                nombre=prop.nombre,
                apellido=prop.apellido,
                calle=prop.calle,
                nroCalle=prop.nroCalle,
                piso=prop.piso,
                nroDpto=prop.nroDpto,
                areaCelular=prop.areaCelular,
                nroCelular=prop.nroCelular,
                email=prop.email
            )

            session.add(nuevo_propietario)
            session.flush()

            prop_id = nuevo_propietario.idPropietario
        else:
            # ----------------------------------------------------------
            # Propietario existente
            #
            # El CUIL/CUIT NO se modifica.
            # Actualizamos solamente sus demás datos.
            # ----------------------------------------------------------
            existing_propietario.nombre = prop.nombre
            existing_propietario.apellido = prop.apellido
            existing_propietario.calle = prop.calle
            existing_propietario.nroCalle = prop.nroCalle
            existing_propietario.piso = prop.piso
            existing_propietario.nroDpto = prop.nroDpto
            existing_propietario.areaCelular = prop.areaCelular
            existing_propietario.nroCelular = prop.nroCelular
            existing_propietario.email = prop.email

            prop_id = existing_propietario.idPropietario

        # --------------------------------------------------------------
        # Si este propietario fue marcado como baja, NO debe quedar
        # como vigente.
        # --------------------------------------------------------------
        if (
            prop_id in ids_propietarios_fisicos
            or prop_id in ids_propietarios_baja_logica
        ):
            continue

        ids_propietarios_vigentes.add(prop_id)

        # --------------------------------------------------------------
        # Buscar si ya existe una relación activa
        # --------------------------------------------------------------
        relacion_activa = next(
            (
                relacion
                for relacion in relaciones_propietarios_activas
                if relacion.idPropietario == prop_id
                and relacion.idPropietario not in ids_propietarios_fisicos
                and relacion.idPropietario not in ids_propietarios_baja_logica
            ),
            None
        )

        if relacion_activa:
            # ----------------------------------------------------------
            # Ya estaba relacionado:
            # solamente actualizamos figura principal.
            # ----------------------------------------------------------
            relacion_activa.figuraPpal = p["figuraPpal"]
        else:
            # ----------------------------------------------------------
            # Es un propietario nuevo para este expediente.
            # ----------------------------------------------------------
            nueva_relacion = Expediente_PropietarioModel(
                idExpediente=idExpediente,
                idPropietario=prop_id,
                figuraPpal=p["figuraPpal"],
                fechaInicio=fecha_fin,
                fechaFin=None
            )

            session.add(nueva_relacion)

    # ----------------------------------------------------------------------
    # 6) Cerrar relaciones activas que ya no vienen como vigentes
    # ----------------------------------------------------------------------
    # Esto contempla, por ejemplo, un propietario que desapareció del
    # formulario sin haber sido marcado explícitamente.
    #
    # Las bajas físicas y lógicas ya fueron procesadas arriba.
    # ----------------------------------------------------------------------
    for relacion in relaciones_propietarios_activas:

        if relacion.idPropietario in ids_propietarios_fisicos:
            continue

        if relacion.idPropietario in ids_propietarios_baja_logica:
            continue

        if relacion.idPropietario not in ids_propietarios_vigentes:
            relacion.fechaFin = fecha_fin

    # ----------------------------------------------------------------------
    # 7) Flush
    # ----------------------------------------------------------------------
    session.flush()  
    
# Funcion que sincronizar las relaciones profesionales existentes con lo que vienen del formulario.
# La funcion principal es mantener la persistencia:
#   1 - Historial
#   2 - Baja fisica
#   3 - Baja logica
#   4 - Altas
#   5 - Actualizaciones
#   6 - Relaciones
def procesarProfesionalesCompleto(session: Session, idExpediente : int, profesionales : list[dict], profesionales_eliminados: list[dict]) -> None:
        fecha_fin = datetime.now()

        # ==================================================================
        # 1) Obtener relaciones actualmente activas
        # ==================================================================
        relaciones_profesionales_activas = session.exec(
            select(Expediente_ProfesionalModel).where(
                (Expediente_ProfesionalModel.idExpediente == idExpediente) &
                (Expediente_ProfesionalModel.fechaFin.is_(None))
            )
        ).all()

        # ==================================================================
        # 2) Identificar bajas solicitadas desde el frontend
        # ==================================================================
        ids_profesionales_fisicos = set()
        ids_profesionales_baja_logica = set()

        for eliminado in profesionales_eliminados:
            id_profesional = eliminado.get("idProfesional")
            tipo_borrado = eliminado.get("tipoBorrado")

            if not id_profesional:
                continue

            if tipo_borrado == "FISICO":
                ids_profesionales_fisicos.add(int(id_profesional))

            elif tipo_borrado == "BAJA":
                ids_profesionales_baja_logica.add(int(id_profesional))

        # ==================================================================
        # 3) BAJAS FÍSICAS
        # ==================================================================
        for relacion in relaciones_profesionales_activas:
            if relacion.idProfesional in ids_profesionales_fisicos:
                session.delete(relacion)

        # ==================================================================
        # 4) BAJAS LÓGICAS
        # ==================================================================
        for relacion in relaciones_profesionales_activas:
            if relacion.idProfesional in ids_profesionales_baja_logica:
                relacion.fechaFin = fecha_fin

        # ==================================================================
        # 5) Procesar profesionales que siguen vigentes
        # ==================================================================
        ids_profesionales_vigentes = set()

        for p in profesionales:
            id_profesional = p.idProfesional

            # --------------------------------------------------------------
            # Si fue marcado para baja, no debe quedar vigente.
            # --------------------------------------------------------------
            if (
                id_profesional in ids_profesionales_fisicos
                or id_profesional in ids_profesionales_baja_logica
            ):
                continue

            ids_profesionales_vigentes.add(id_profesional)

            # --------------------------------------------------------------
            # Buscar relación activa existente
            # --------------------------------------------------------------
            relacion_activa = next(
                (
                    relacion
                    for relacion in relaciones_profesionales_activas
                    if relacion.idProfesional == id_profesional
                    and relacion.idProfesional not in ids_profesionales_fisicos
                    and relacion.idProfesional not in ids_profesionales_baja_logica
                ),
                None
            )

            if relacion_activa:
                # ----------------------------------------------------------
                # Ya existe la relación.
                # Solamente actualizamos contactoPpal.
                # ----------------------------------------------------------
                relacion_activa.contactoPpal = p.contactoPpal
            else:
                # ----------------------------------------------------------
                # Profesional nuevo para este expediente.
                # ----------------------------------------------------------
                nueva_relacion = Expediente_ProfesionalModel(
                    idExpediente=idExpediente,
                    idProfesional=id_profesional,
                    contactoPpal=p.contactoPpal,
                    fechaIngresoSistema=fecha_fin,
                    fechaFin=None
                )

                session.add(nueva_relacion)

        # ==================================================================
        # 6) Cerrar relaciones que ya no vienen como vigentes
        # ==================================================================
        for relacion in relaciones_profesionales_activas:
            if relacion.idProfesional in ids_profesionales_fisicos:
                continue

            if relacion.idProfesional in ids_profesionales_baja_logica:
                continue

            if relacion.idProfesional not in ids_profesionales_vigentes:
                relacion.fechaFin = fecha_fin

        # ==================================================================
        # 7) Flush
        # ==================================================================
        session.flush()  

#=================================================================================
# FIN Update
#=================================================================================

def delete_expediente_profesional(session: Session, expediente : ExpedienteModel):  
    try:
        session.exec(
            sql_delete(Expediente_ProfesionalModel).where(
                Expediente_ProfesionalModel.idExpediente == expediente.idExpediente
            )
        )

        session.commit()
        
        return expediente
    except Exception:
        session.rollback()
        raise

'''def delete(session: Session, expediente : ExpedienteModel):  #creeria que no se puede eliminar un expedeinte ingresado o bien ver cuando!!!!! En proceso de analisis
    #session.delete(expediente)
    #session.commit()

    return expediente
'''

def _obtener_ultimo_ciclo_cargado(expediente: ExpedienteModel):
    if not expediente.ciclos:
        return None
    ciclos_abiertos = [c for c in expediente.ciclos if c.fechaFin is None]
    if ciclos_abiertos:
        return max(ciclos_abiertos, key=lambda c: c.fechaInicio)
    return max(expediente.ciclos, key=lambda c: c.fechaInicio)

def _esta_en_archivo(expediente: ExpedienteModel) -> bool:
    ultimo_ciclo = _obtener_ultimo_ciclo_cargado(expediente)
    if not ultimo_ciclo:
        return False
    return (
        ultimo_ciclo.fechaFin is not None
        and ultimo_ciclo.fechaArchivo is not None
        and ultimo_ciclo.fechaRecuperacion is None
    )

def buscar_expedientes_archivados(
    session: Session,
    nroExpedienteMesaEntrada: str = None,
    anio: str = None,
    nro_partida: str = None,
    propietario: str = None,
    idTipoExpediente: int = None,
    observacionArchivo: str = None,
    fechaArchivoDesde = None,
    fechaArchivoHasta = None
):
    stmt = (
        select(ExpedienteModel)
        .options(
            selectinload(ExpedienteModel.tipoExpediente),

            selectinload(ExpedienteModel.ciclos)
                .selectinload(Expediente_CicloModel.usuario_archivo),

            selectinload(ExpedienteModel.ciclos)
                .selectinload(Expediente_CicloModel.estados)
                .selectinload(Expediente_EstadoExpedienteModel.estado),

            selectinload(ExpedienteModel.ciclos)
                .selectinload(Expediente_CicloModel.tipos)
                .selectinload(Expediente_TipoObraModel.tipos),

            selectinload(ExpedienteModel.estados)
                .selectinload(Expediente_EstadoExpedienteModel.estado),

            selectinload(ExpedienteModel.tipos)
                .selectinload(Expediente_TipoObraModel.tipos),

            selectinload(ExpedienteModel.propietarios)
                .selectinload(Expediente_PropietarioModel.propietario)
        )
    )

    if anio:
        stmt = stmt.where(ExpedienteModel.anioMesaEntrada == int(anio))

    if nro_partida:
        stmt = stmt.where(ExpedienteModel.nroPartida.contains(nro_partida))

    if idTipoExpediente:
        stmt = stmt.where(ExpedienteModel.idTipoExpediente == idTipoExpediente)

    expedientes = session.exec(stmt).all()

    # Solo expedientes cuyo último ciclo está actualmente EN ARCHIVO
    expedientes = [e for e in expedientes if _esta_en_archivo(e)]

    # Filtro por número (busca coincidencia en Legajo, Mesa de Entrada o Nro. Expediente)
    if nroExpedienteMesaEntrada:
        nro_buscado = str(nroExpedienteMesaEntrada).strip()
        filtrados_nro = []
        for e in expedientes:
            if (
                (e.nroLegajo is not None and str(e.nroLegajo) == nro_buscado)
                or (e.nroExpedienteMesaEntrada is not None and str(e.nroExpedienteMesaEntrada).strip() == nro_buscado)
                or (e.nroExpediente is not None and str(e.nroExpediente) == nro_buscado)
            ):
                filtrados_nro.append(e)
        expedientes = filtrados_nro

    # Filtro propietario
    if propietario:
        prop_q = propietario.strip().lower()
        expedientes = [
            e for e in expedientes
            if any(
                p.propietario and prop_q in f"{p.propietario.apellido} {p.propietario.nombre}".lower()
                for p in e.propietarios
            )
        ]

    # Filtro descripción / ubicación de archivo
    if observacionArchivo:
        obs_q = observacionArchivo.strip().lower()
        filtrados_obs = []
        for e in expedientes:
            ciclo = _obtener_ultimo_ciclo_cargado(e)
            if ciclo and ciclo.observacionArchivo and obs_q in ciclo.observacionArchivo.lower():
                filtrados_obs.append(e)
        expedientes = filtrados_obs

    # Filtro rango de fecha de archivado
    if fechaArchivoDesde:
        desde_dt = datetime.combine(fechaArchivoDesde, time.min)
        expedientes = [
            e for e in expedientes
            if _obtener_ultimo_ciclo_cargado(e)
            and _obtener_ultimo_ciclo_cargado(e).fechaArchivo >= desde_dt
        ]

    if fechaArchivoHasta:
        hasta_dt = datetime.combine(fechaArchivoHasta, time.max)
        expedientes = [
            e for e in expedientes
            if _obtener_ultimo_ciclo_cargado(e)
            and _obtener_ultimo_ciclo_cargado(e).fechaArchivo <= hasta_dt
        ]

    # Ordenar por fecha de archivado más reciente primero
    expedientes.sort(
        key=lambda e: _obtener_ultimo_ciclo_cargado(e).fechaArchivo or datetime.min,
        reverse=True
    )

    return expedientes

def buscar_expedientes_historicos(
    session: Session,
    nroExpedienteMesaEntrada: str = None,
    anio: str = None,
    nro_partida: str = None,
    propietario: str = None,
    idTipoExpediente: int = None,
    idEstadoExpediente: int = None,
    enArchivo: str = None
):
    stmt = (
        select(ExpedienteModel)
        .where(ExpedienteModel.boolHistorico == True)
        .options(
            selectinload(ExpedienteModel.tipoExpediente),

            selectinload(ExpedienteModel.ciclos)
                .selectinload(Expediente_CicloModel.estados)
                .selectinload(Expediente_EstadoExpedienteModel.estado),

            selectinload(ExpedienteModel.ciclos)
                .selectinload(Expediente_CicloModel.tipos)
                .selectinload(Expediente_TipoObraModel.tipos),

            selectinload(ExpedienteModel.estados)
                .selectinload(Expediente_EstadoExpedienteModel.estado),

            selectinload(ExpedienteModel.tipos)
                .selectinload(Expediente_TipoObraModel.tipos),

            selectinload(ExpedienteModel.propietarios)
                .selectinload(Expediente_PropietarioModel.propietario)
        )
    )

    if nro_partida:
        stmt = stmt.where(ExpedienteModel.nroPartida.contains(nro_partida.strip()))

    if idTipoExpediente:
        stmt = stmt.where(ExpedienteModel.idTipoExpediente == idTipoExpediente)

    expedientes = session.exec(stmt).all()

    # Filtro año (coincidencia en año de Mesa de Entrada, Expediente o Permiso)
    if anio and str(anio).strip().isdigit():
        anio_int = int(str(anio).strip())
        expedientes = [
            e for e in expedientes
            if e.anioMesaEntrada == anio_int
            or e.anioExpediente == anio_int
            or e.anioPermiso == anio_int
        ]

    # Filtro por número (coincidencia en Legajo, Nro. Expediente, Nro. Permiso o Mesa de Entrada)
    if nroExpedienteMesaEntrada:
        nro_buscado = str(nroExpedienteMesaEntrada).strip()
        expedientes = [
            e for e in expedientes
            if (e.nroLegajo is not None and str(e.nroLegajo) == nro_buscado)
            or (e.nroExpediente is not None and str(e.nroExpediente) == nro_buscado)
            or (e.nroPermiso is not None and str(e.nroPermiso) == nro_buscado)
            or (e.nroExpedienteMesaEntrada is not None and str(e.nroExpedienteMesaEntrada).strip() == nro_buscado)
        ]

    # Filtro propietario
    if propietario:
        prop_q = propietario.strip().lower()
        expedientes = [
            e for e in expedientes
            if any(
                p.propietario and prop_q in f"{p.propietario.apellido} {p.propietario.nombre}".lower()
                for p in e.propietarios
            )
        ]

    # Filtro estado actual
    if idEstadoExpediente:
        filtrados = []
        for e in expedientes:
            ciclo_actual = _obtener_ultimo_ciclo_cargado(e)
            estados_fuente = ciclo_actual.estados if (ciclo_actual and ciclo_actual.estados) else e.estados
            if not estados_fuente:
                continue
            ultimo_estado = max(
                estados_fuente,
                key=lambda x: (x.fechaCambioEstado, x.idExpediente_EstadoExpediente or 0)
            )
            if ultimo_estado.idEstadoExpediente == idEstadoExpediente:
                filtrados.append(e)
        expedientes = filtrados

    # Filtro ubicación / archivo
    if enArchivo == "SI":
        expedientes = [e for e in expedientes if _esta_en_archivo(e)]
    elif enArchivo == "NO":
        expedientes = [e for e in expedientes if not _esta_en_archivo(e)]

    # Ordenar por año y número de legajo descendente
    expedientes.sort(
        key=lambda e: (e.anioMesaEntrada or 0, e.nroLegajo or 0, e.idExpediente or 0),
        reverse=True
    )

    return expedientes

def buscar_expedientes(session: Session, nroExpedienteMesaEntrada: str = None, anio: str = None, nro_partida: str = None, propietario: str = None, idTipoExpediente: int = None, idEstadoExpediente: int = None, fechaDesde = None, fechaHasta = None, enArchivo: str = None):
    stmt = (
        select(ExpedienteModel)
        .options(
            selectinload(ExpedienteModel.tipoExpediente),

            selectinload(ExpedienteModel.ciclos)
                .selectinload(Expediente_CicloModel.estados)
                .selectinload(Expediente_EstadoExpedienteModel.estado),

            selectinload(ExpedienteModel.ciclos)
                .selectinload(Expediente_CicloModel.tipos)
                .selectinload(Expediente_TipoObraModel.tipos),

            selectinload(ExpedienteModel.estados)
                .selectinload(
                    Expediente_EstadoExpedienteModel.estado
                ),

            selectinload(ExpedienteModel.tipos)
                .selectinload(
                    Expediente_TipoObraModel.tipos
                ),

            selectinload(ExpedienteModel.propietarios)
                .selectinload(
                    Expediente_PropietarioModel.propietario
                )
        )
    )

    if nroExpedienteMesaEntrada:
        stmt = stmt.where(
            ExpedienteModel.nroExpedienteMesaEntrada == int(nroExpedienteMesaEntrada)
        )

    if anio:
        stmt = stmt.where(
            ExpedienteModel.anioMesaEntrada == int(anio)
        )

    if nro_partida:
        stmt = stmt.where(
            ExpedienteModel.nroPartida.contains(nro_partida)
        )

    if idTipoExpediente:
        stmt = stmt.where(
            ExpedienteModel.idTipoExpediente == idTipoExpediente
        )

    if fechaDesde:
        stmt = stmt.where(
            ExpedienteModel.fechaIngresoSistema >= fechaDesde
        )
    
    if fechaHasta:
        fechaHastaDT = datetime.combine(fechaHasta, time.max)

        stmt = stmt.where(
            ExpedienteModel.fechaIngresoSistema <= fechaHastaDT
        )

    expedientes = session.exec(stmt).all()

    # filtro propietario
    if propietario:
        propietario = propietario.lower()

        expedientes = [
            e for e in expedientes
            if any(
                propietario in
                (
                    f"{p.propietario.apellido} "
                    f"{p.propietario.nombre}"
                ).lower()
                for p in e.propietarios
            )
        ]  

    # filtro estado actual
    if idEstadoExpediente:
        filtrados = []

        for e in expedientes:

            if not e.estados:
                continue

            ultimo_estado = max(e.estados, key=lambda x: x.fechaCambioEstado)

            if (ultimo_estado.idEstadoExpediente == idEstadoExpediente):
                filtrados.append(e)

        expedientes = filtrados

    # filtro ubicacion / archivo
    if enArchivo == "SI":
        expedientes = [e for e in expedientes if _esta_en_archivo(e)]
    elif enArchivo == "NO":
        expedientes = [e for e in expedientes if not _esta_en_archivo(e)]

    return expedientes
                  
def buscar_expedientesProfesional(session: Session, nroExpedienteMesaEntrada: str = None, anio: str = None, nro_partida: str = None, propietario: str = None, idProfesional: int = None,idTipoExpediente: int = None, idEstadoExpediente: int = None, fechaDesde = None, fechaHasta = None, enArchivo: str = None):
    stmt = (
        select(ExpedienteModel)
        .distinct()
        .options(
            selectinload(ExpedienteModel.tipoExpediente),

            selectinload(ExpedienteModel.ciclos)
                .selectinload(Expediente_CicloModel.estados)
                .selectinload(Expediente_EstadoExpedienteModel.estado),

            selectinload(ExpedienteModel.ciclos)
                .selectinload(Expediente_CicloModel.tipos)
                .selectinload(Expediente_TipoObraModel.tipos),

            selectinload(ExpedienteModel.estados)
                .selectinload(
                    Expediente_EstadoExpedienteModel.estado
                ),

            selectinload(ExpedienteModel.tipos)
                .selectinload(
                    Expediente_TipoObraModel.tipos
                ),

            selectinload(ExpedienteModel.propietarios)
                .selectinload(
                    Expediente_PropietarioModel.propietario
                ),

            selectinload(ExpedienteModel.profesionales)
                .selectinload(
                    Expediente_ProfesionalModel.profesional
                )
        )
        .join(
            Expediente_ProfesionalModel,
            ExpedienteModel.idExpediente == Expediente_ProfesionalModel.idExpediente
        )
        .join(
            ProfesionalModel,
            ProfesionalModel.idProfesional == Expediente_ProfesionalModel.idProfesional
        )
    )

    if nroExpedienteMesaEntrada:
        stmt = stmt.where(
            ExpedienteModel.nroLegajo == int(nroExpedienteMesaEntrada)
        )

    if anio:
        stmt = stmt.where(
            ExpedienteModel.anioMesaEntrada == int(anio)
        )

    if nro_partida:
        stmt = stmt.where(
            ExpedienteModel.nroPartida.contains(nro_partida)
        )

    if idTipoExpediente:
        stmt = stmt.where(
            ExpedienteModel.idTipoExpediente == idTipoExpediente
        )

    if fechaDesde:
        stmt = stmt.where(
            ExpedienteModel.fechaIngresoSistema >= fechaDesde
        )
    
    if fechaHasta:
        fechaHastaDT = datetime.combine(fechaHasta, time.max)

        stmt = stmt.where(
            ExpedienteModel.fechaIngresoSistema <= fechaHastaDT
        )

    if idProfesional:
            stmt = stmt.where(
                ProfesionalModel.idProfesional == idProfesional
            )

    expedientes = session.exec(stmt).all()

    # filtro propietario
    if propietario:
        propietario = propietario.lower()

        expedientes = [
            e for e in expedientes
            if any(
                propietario in
                (
                    f"{p.propietario.apellido} "
                    f"{p.propietario.nombre}"
                ).lower()
                for p in e.propietarios
            )
        ]
       
    # filtro estado actual
    if idEstadoExpediente:
        filtrados = []

        for e in expedientes:
            if not e.estados:
                continue

            ultimo_estado = max(e.estados, key=lambda x: x.fechaCambioEstado)

            if (ultimo_estado.idEstadoExpediente == idEstadoExpediente):
                filtrados.append(e)

        expedientes = filtrados

    # filtro ubicacion / archivo
    if enArchivo == "SI":
        expedientes = [e for e in expedientes if _esta_en_archivo(e)]
    elif enArchivo == "NO":
        expedientes = [e for e in expedientes if not _esta_en_archivo(e)]
        
    return expedientes   

def buscar_historialEstadosExpediente(session: Session, nroExpedienteMesaEntrada: str = None, anio: str = None, nro_partida: str = None, propietario: str = None,idTipoExpediente: int = None, enArchivo: str = None):
    stmt = (
        select(ExpedienteModel)
        .distinct()
        .options(

            selectinload(
                ExpedienteModel.tipoExpediente
            ),

            selectinload(
                ExpedienteModel.ciclos
            ),

            selectinload(
                ExpedienteModel.estados
            ).selectinload(
                Expediente_EstadoExpedienteModel.estado
            ),

            selectinload(
                ExpedienteModel.estados
            ).selectinload(
                Expediente_EstadoExpedienteModel.usuario
            ),

            selectinload(
                ExpedienteModel.propietarios
            ).selectinload(
                Expediente_PropietarioModel.propietario
            )
        )
    )

    if nroExpedienteMesaEntrada:
        stmt = stmt.where(
            ExpedienteModel.nroLegajo == cast(ExpedienteModel.nroExpedienteMesaEntrada, Integer)
        )

    if anio:
        stmt = stmt.where(
            ExpedienteModel.anioMesaEntrada == int(anio)
        )

    if nro_partida:
        stmt = stmt.where(
            ExpedienteModel.nroPartida.contains(nro_partida)
        )

    if idTipoExpediente:
        stmt = stmt.where(
            ExpedienteModel.idTipoExpediente == idTipoExpediente
        )

    stmt = stmt.order_by(
                        ExpedienteModel.anioMesaEntrada.desc(),
                        cast(ExpedienteModel.nroExpedienteMesaEntrada, Integer).desc()               
                    )

    expedientes = session.exec(stmt).all()

    if enArchivo == "SI":
        expedientes = [e for e in expedientes if _esta_en_archivo(e)]
    elif enArchivo == "NO":
        expedientes = [e for e in expedientes if not _esta_en_archivo(e)]

    for expediente in expedientes:
        expediente.estados.sort(
            key=lambda x: x.fechaCambioEstado,
            reverse=True
        )

        for estado in expediente.estados:
            print(
                estado.fechaCambioEstado,
                estado.estado.descripcion
            )

    return expedientes

def estadistica_expedientesXEstados(session: Session, fechaDesde = None, fechaHasta = None):
    stmt = (
            select(
                EstadoExpedienteModel.nombre.label("estado"),
                EstadoExpedienteModel.colorBadge.label("colorBadge"),
                func.count(
                    distinct(
                        Expediente_EstadoExpedienteModel.idExpediente
                    )
                ).label("cantidad")
            )
            .join(
                Expediente_EstadoExpedienteModel,
                EstadoExpedienteModel.idEstadoExpediente
                ==
                Expediente_EstadoExpedienteModel.idEstadoExpediente
            )
        )

    #Aplicar filtros
    if fechaDesde:
        stmt = stmt.where(
            Expediente_EstadoExpedienteModel.fechaCambioEstado >= fechaDesde
        )

    if fechaHasta:
        stmt = stmt.where(
            Expediente_EstadoExpedienteModel.fechaCambioEstado <= fechaHasta
        )

    #Agrupar
    stmt = (
        stmt
        .group_by(
            EstadoExpedienteModel.idEstadoExpediente,
            EstadoExpedienteModel.nombre,
            EstadoExpedienteModel.colorBadge
        )
        .order_by(
            EstadoExpedienteModel.idEstadoExpediente
        )
    )    

    return session.exec(stmt).all()
      