from sqlmodel import Session
from typing import List, Optional

from models.expediente_model import ExpedienteModel

from repositories import expediente_repo, propietario_repo

#Estado Expediente
ESTADOEXPEDIENTE_FINALIZADO = 8     # "EXPEDIENTE_FINALIZADO"

class ExpedienteService:

    # Helper para convertir campos vacíos a None
    def clean_int(value):
        return int(value) if isinstance(value, int) or (isinstance(value, str) and value.strip().isdigit()) else None
    
    def obtener_proximo_nro_legajo(self, anioMesaEntrada: int) -> int:
        return expediente_repo.get_next_nro_legajo(self.session, anioMesaEntrada)
    
    def obtener_proximo_nro_expediente(self, anio: int) -> int:
        return expediente_repo.get_next_nro_expediente(self.session, anio)

    def obtener_proximo_nro_permiso(self, anio: int) -> int:
        return expediente_repo.get_next_nro_permiso(self.session, anio)
    
    def __init__(self, session: Session):
        self.session = session

    def listar_expedientes(self) -> List[ExpedienteModel]: 
        expedientes=expediente_repo.get_all(self.session)

        # Extraer el último estado asignado por expediente y generar un nuevo objeto expedientes con los datos extraidos de expediente 
        # agregados el id del ultimo estado y la fecha de la ultima modficacion del estado para mostrar en al tabla, ya que es una relacion n a n
        expedientes_con_estado = [] 

        for exp in expedientes:
            ultimo_estado_id = None 
            ultimo_estado_nombre = "Sin estado" 

            # ----------------------------------------- 
            #  DETERMINAR EL CICLO A MOSTRAR 
            # ----------------------------------------- 
            ciclo_actual = None 

            if exp.ciclos: 
                # Primero busco un ciclo sin finalizar 
                ciclos_sin_finalizar = [ 
                    ciclo 
                    for ciclo in exp.ciclos 
                    if ciclo.fechaFin is None 
                ] 

                if ciclos_sin_finalizar: 
                    # Si existe un ciclo sin finalizar, tomo el último 
                    ciclo_actual = max( ciclos_sin_finalizar, key=lambda c: c.fechaInicio ) 
                else: 
                    # Si todos están finalizados, tomo el último ciclo finalizado 
                    ciclos_finalizados = [ 
                        ciclo 
                        for ciclo in exp.ciclos 
                        if ciclo.fechaFin is not None 
                    ] 
                    if ciclos_finalizados: 
                        ciclo_actual = max( ciclos_finalizados, key=lambda c: c.fechaInicio )

            # ----------------------------------------- 
            #  ÚLTIMO ESTADO DEL CICLO 
            #  -----------------------------------------  
            if ciclo_actual and ciclo_actual.estados: 
                ultimo_rel = max( ciclo_actual.estados, key=lambda e: e.fechaCambioEstado ) 
                ultimo_estado_id = ultimo_rel.idEstadoExpediente 
                ultimo_estado_nombre = ( ultimo_rel.estado.nombre if ultimo_rel.estado else "Sin estado" )    

            # -----------------------------------------
            # TIPOS DE OBRA DEL CICLO 
            # -----------------------------------------          
            tipos_obra_ids = [] 
            if ciclo_actual and ciclo_actual.tipos: 
                tipos_obra_ids = [ t.idTipoObra for t in ciclo_actual.tipos ]
            
            propietarios_activos = [
                    p for p in exp.propietarios
                    if p.fechaFin is None
                ]

            propietario_principal = ""

            for p in propietarios_activos:
                if p.figuraPpal == 1:
                    propietario_principal = (
                        f"{p.propietario.apellido}, "
                        f"{p.propietario.nombre}"
                    )
                    break

            en_archivo = (
                ciclo_actual is not None
                and ciclo_actual.fechaFin is not None
                and ciclo_actual.fechaArchivo is not None
                and ciclo_actual.fechaRecuperacion is None
            )
            fecha_archivo = (
                ciclo_actual.fechaArchivo.strftime('%d/%m/%Y %H:%M')
                if ciclo_actual and ciclo_actual.fechaArchivo
                else None
            )
            observacion_archivo = (
                ciclo_actual.observacionArchivo
                if ciclo_actual and ciclo_actual.observacionArchivo
                else ""
            )

            expedientes_con_estado.append({ 
                "expediente": exp, 
                "ultimo_estado_id": ultimo_estado_id, 
                "ultimo_estado_nombre": ultimo_estado_nombre, 
                "tiposObra": tipos_obra_ids, 
                "propietarioPrincipal": propietario_principal, 
                "idCiclo": ciclo_actual.idCiclo if ciclo_actual else None,

                # True = ciclo abierto
                # False = ciclo finalizado
                "cicloActivo": (ciclo_actual is not None and ciclo_actual.fechaFin is None),

                # True si el último estado es FINALIZADO
                "esFinalizado": (ultimo_estado_id == ESTADOEXPEDIENTE_FINALIZADO),

                # Datos de archivo del último ciclo
                "enArchivo": en_archivo,
                "fechaArchivo": fecha_archivo,
                "observacionArchivo": observacion_archivo
               
            })

        return expedientes_con_estado       

    
    def listar_expedientesFinalizados(self) -> List[ExpedienteModel]:

        expedientes=expediente_repo.get_all(self.session)

        # Extraer el último estado asignado por expediente y generar un nuevo objeto expedientes con los datos extraidos de expediente 
        # agregados el id del ultimo estado y la fecha de la ultima modficacion del estado para mostrar en al tabla, ya que es una relacion n a n
        expedientes_con_estado = []
        for exp in expedientes:
            ultimo_estado_id = None
            ultimo_estado_nombre = "Sin estado"

            for e in exp.estados:
                print(e.idRelacion, e.fechaCambioEstado, e.idEstadoExpediente)
          
            if exp.estados:
                ultimo_rel = max(
                    exp.estados,
                    key=lambda e: e.fechaCambioEstado
                )

                ultimo_estado_id = ultimo_rel.idEstadoExpediente
                ultimo_estado_nombre = (
                    ultimo_rel.estado.nombre
                    if ultimo_rel.estado else "Sin estado"
                )

            tipos_obra_ids = [t.idTipoObra for t in exp.tipos] if exp.tipos else []

            propietario_principal = ""

            for p in exp.propietarios:
                if p.figuraPpal == 1:
                    propietario_principal = (
                        f"{p.propietario.apellido}, "
                        f"{p.propietario.nombre}"
                    )
                    break
    
            expedientes_con_estado.append({
                "expediente": exp,
                "ultimo_estado_id": ultimo_estado_id,
                "ultimo_estado_nombre": ultimo_estado_nombre,
                "tiposObra": tipos_obra_ids,
                "propietarioPrincipal": propietario_principal
            })

        return  expedientes_con_estado

    #Obtener Expediente por id
    def obtener_expediente_por_id(self, id: int) -> Optional[ExpedienteModel]:
        return expediente_repo.get_by_id(self.session, id)

    #Obtener Expediente por idTipoExpediente
    def obtener_expediente_por_idTipoExpediente(self, id: int) -> List[ExpedienteModel]:
        return expediente_repo.get_by_idTipoExpediente(self.session, id)
    
    #Obtener Expediente por idInspector
    def obtener_expediente_por_idInspector(self, id: int) -> List[ExpedienteModel]:
        return expediente_repo.get_by_idInspector(self.session, id)

    #Obtener propietarios del Expedeinte. relacion N a N
    def get_propietarios(self, idExpediente: int):
        return expediente_repo.get_propietarios(self.session,idExpediente)

    #Obtener profesionales del Expediente. relacion N a N
    def get_profesionales(self, idExpediente: int):
        return expediente_repo.get_profesionales(self.session,idExpediente)

    #Obtener estados del Expediente. relacion N a N
    def get_estados(self, idExpediente: int, idCiclo: int):
        return expediente_repo.get_estados(self.session, idExpediente, idCiclo)

    #Obtener estados del Expediente con ciclos. relacion N a N
    def get_historial_expediente(self, idExpediente: int):
        ciclos = expediente_repo.get_ciclos_expediente(self.session, idExpediente)
        propietarios_hist = expediente_repo.get_propietarios_historial(self.session, idExpediente)
        profesionales_hist = expediente_repo.get_profesionales_historial(self.session, idExpediente)
       
        historial = []

        for ciclo in ciclos:
            estados = self.get_estados(
                idExpediente,
                ciclo.idCiclo
            )

            # Tipos de obra del ciclo
            tipos_obra = [
                rel.tipos.nombre
                for rel in (ciclo.tipos or [])
                if rel.tipos
            ]

            # Forma de pago registrada en el ciclo
            tiene_pago = any([
                ciclo.idTipoPago is not None,
                ciclo.fechaPagoContado is not None,
                ciclo.cantCuotas is not None,
                ciclo.fechaPagoPrimerCta is not None,
                ciclo.fechaPagoUltimaCta is not None,
            ])
            pago_info = None
            if tiene_pago:
                pago_info = {
                    "tipoPago": ciclo.tipo_pago.nombre if ciclo.tipo_pago else None,
                    "fechaPagoContado": ciclo.fechaPagoContado.strftime('%d/%m/%Y') if ciclo.fechaPagoContado else None,
                    "cantCuotas": ciclo.cantCuotas,
                    "fechaPagoPrimerCta": ciclo.fechaPagoPrimerCta.strftime('%d/%m/%Y') if ciclo.fechaPagoPrimerCta else None,
                    "fechaPagoUltimaCta": ciclo.fechaPagoUltimaCta.strftime('%d/%m/%Y') if ciclo.fechaPagoUltimaCta else None,
                }

            # Propietarios activos durante el período del ciclo
            ciclo_ini = ciclo.fechaInicio
            ciclo_fin = ciclo.fechaFin
            propietarios_ciclo = []
            for rel in propietarios_hist:
                if not rel.propietario:
                    continue
                empezo_antes_del_fin = (
                    ciclo_fin is None
                    or rel.fechaInicio is None
                    or rel.fechaInicio <= ciclo_fin
                )
                termino_despues_del_inicio = (
                    rel.fechaFin is None
                    or ciclo_ini is None
                    or rel.fechaFin >= ciclo_ini
                )
                if empezo_antes_del_fin and termino_despues_del_inicio:
                    propietarios_ciclo.append({
                        "nombre": f"{rel.propietario.apellido}, {rel.propietario.nombre}",
                        "cuil": rel.propietario.cuil_cuit,
                        "ppal": rel.figuraPpal == 1,
                        "vigente": rel.fechaFin is None,
                        "fechaInicio": rel.fechaInicio.strftime('%d/%m/%Y') if rel.fechaInicio else None,
                        "fechaFin": rel.fechaFin.strftime('%d/%m/%Y') if rel.fechaFin else None,
                    })

            # Profesionales activos durante el período del ciclo
            profesionales_ciclo = []
            for rel in profesionales_hist:
                if not rel.profesional:
                    continue
                empezo_antes_del_fin = (
                    ciclo_fin is None
                    or rel.fechaInicio is None
                    or rel.fechaInicio <= ciclo_fin
                )
                termino_despues_del_inicio = (
                    rel.fechaFin is None
                    or ciclo_ini is None
                    or rel.fechaFin >= ciclo_ini
                )
                if empezo_antes_del_fin and termino_despues_del_inicio:
                    profesionales_ciclo.append({
                        "nombre": f"{rel.profesional.apellido}, {rel.profesional.nombre}",
                        "matricula": rel.profesional.matricula,
                        "ppal": rel.contactoPpal == 1,
                        "vigente": rel.fechaFin is None,
                        "fechaInicio": rel.fechaInicio.strftime('%d/%m/%Y') if rel.fechaInicio else None,
                        "fechaFin": rel.fechaFin.strftime('%d/%m/%Y') if rel.fechaFin else None,
                    })

            historial.append({
                "idCiclo": ciclo.idCiclo,
                "nroCiclo": ciclo.nroCiclo,
                "fechaInicio": (
                    ciclo.fechaInicio.strftime('%Y-%m-%d %H:%M:%S')
                    if ciclo.fechaInicio else None
                ),
                "fechaFin": (
                    ciclo.fechaFin.strftime('%Y-%m-%d %H:%M:%S')
                    if ciclo.fechaFin else None
                ),
                "motivo": ciclo.motivo,
                "fechaArchivo": (
                    ciclo.fechaArchivo.strftime('%Y-%m-%d %H:%M:%S')
                    if ciclo.fechaArchivo else None
                ),
                "observacionArchivo": ciclo.observacionArchivo,
                "usuarioArchivo": (
                    ciclo.usuario_archivo.usuario
                    if ciclo.usuario_archivo else None
                ),
                "fechaRecuperacion": (
                    ciclo.fechaRecuperacion.strftime('%Y-%m-%d %H:%M:%S')
                    if ciclo.fechaRecuperacion else None
                ),
                "tiposObra": tipos_obra,
                "pago": pago_info,
                "propietarios": propietarios_ciclo,
                "profesionales": profesionales_ciclo,
                "estados": estados
            })

        return historial
        
    def crear_expediente(self, nuevoExpediente: ExpedienteModel, idEstadoExpediente: int, lista_tiposObras: list[dict], propietarios_data: list[dict], expedientesProfesionales_data: list[dict]) -> Optional[ExpedienteModel]:
        #validar que no se haya ingresado un nro. de expedeinte de mesa de entrada con el nro y año ingresado
        expediente = expediente_repo.get_by_anioNroExpedienteMesaEntrada(self.session, 0,nuevoExpediente.anioMesaEntrada, nuevoExpediente.nroExpedienteMesaEntrada)
        
        if len(expediente) > 0:
            return "expMesaEntradaExiste"
        
        #Validar que no exista un propietario con el Cuil ingresado
        for p_dict in propietarios_data:
            p = p_dict["propietario"]
            propietario = propietario_repo.get_by_cuit_distintApellido(self.session, p.apellido, p.cuil_cuit)
            if propietario:
                return "duplicado/" +  p.cuil_cuit 
        
        return expediente_repo.create_expediente_completo(self.session,nuevoExpediente,idEstadoExpediente, lista_tiposObras, propietarios_data, expedientesProfesionales_data) 
    
    def crear_expedienteHistorico(self, nuevoExpediente: ExpedienteModel, lista_estados: list[dict], lista_tiposObras: list[dict], propietarios_data: list[dict], expedientesProfesionales_data: list[dict]) -> Optional[ExpedienteModel]:
    #Diferencia con crear_expediente es que este recibe un list[dict] con uno o mas estados por los que paso el expediente
    # Los expedientes historicos pueden o no estar ingresados en el sistema anterior o bien ser parte de archivo y re retoman para hacer por ejemplo una ampliacion.    
        
        # Validar que no se haya ingresado un nro. de expedeinte de mesa de entrada con el nro y año ingresado
        expediente = expediente_repo.get_by_anioNroExpedienteMesaEntrada(self.session, 0, nuevoExpediente.anioMesaEntrada, nuevoExpediente.nroExpedienteMesaEntrada)
        
        if len(expediente) > 0:
            return "expMesaEntradaExiste"
        
        # Validar que no exista expedeinte con nro de legajo/nro expediente/nroPermiso   
        # Es necesario porque en los historicos estos nros los debe ingresar el usaurio a mano, en cambio,
        #  en el agregar Expediente se validan ciertos parametros y se generan automaticamnete tomando como parametroa el ultimo ingresado.
        if nuevoExpediente.anioMesaEntrada is not None and nuevoExpediente.nroLegajo is not None:
            expediente = expediente_repo.get_by_anioNroLegajo(self.session, 0, nuevoExpediente.anioMesaEntrada, nuevoExpediente.nroLegajo)

            if len(expediente) > 0:
                return "expLegajoExiste"
        
        if nuevoExpediente.anioExpediente is not None and nuevoExpediente.nroExpediente is not None:
            expediente = expediente_repo.get_by_anioNroExpediente(self.session, 0, nuevoExpediente.anioExpediente, nuevoExpediente.nroExpediente)

            if len(expediente) > 0:
                return "expExpedienteExiste"

        if nuevoExpediente.anioPermiso is not None and nuevoExpediente.nroPermiso is not None:
            expediente = expediente_repo.get_by_nroPermiso(self.session, 0, nuevoExpediente.anioPermiso, nuevoExpediente.nroPermiso)
        
            if len(expediente) > 0:
                return "expPermisoExiste"

                   
        # Validar que no exista un propietario con el Cuil ingresado
        for p_dict in propietarios_data:
            p = p_dict["propietario"]
            propietario = propietario_repo.get_by_cuit_distintApellido(self.session, p.apellido, p.cuil_cuit)
            if propietario:
                return "duplicado/" +  p.cuil_cuit 
        
        return expediente_repo.create_expediente_historico(self.session,nuevoExpediente, lista_estados, lista_tiposObras, propietarios_data, expedientesProfesionales_data) 
       
    def actualizar_expediente(self, updateExpediente: ExpedienteModel, tipos_obras: set[int], idEstadoExpediente:int, idEstadoExpNuevo:int,propietarios_data: list[dict],profesionales_data: list[dict], propietarios_eliminados: list[dict], profesionales_eliminados: list[dict]) -> Optional[ExpedienteModel]:
        
        # Leer el expediente por id
        expediente = expediente_repo.get_by_id(self.session, updateExpediente.idExpediente)
        
        if not expediente:
            return "noExiste"
        
        # Actualizar campos manualmente
        expediente.nroExpedienteMesaEntrada = updateExpediente.nroExpedienteMesaEntrada
        expediente.anioMesaEntrada = updateExpediente.anioMesaEntrada
        expediente.nroPartida = updateExpediente.nroPartida
        expediente.sucesion = updateExpediente.sucesion
        expediente.observaciones = updateExpediente.observaciones

        expediente.nroExpediente=updateExpediente.nroExpediente,
        expediente.anioExpediente=updateExpediente.anioExpediente,
        expediente.nroPermiso=updateExpediente.nroPermiso,
        expediente.anioPermiso=updateExpediente.anioPermiso,

        expediente.catastroRafam = updateExpediente.catastroRafam

        expediente.idTipoPago=updateExpediente.idTipoPago
        expediente.fechaPagoContado=updateExpediente.fechaPagoContado
        expediente.cantCuotas=updateExpediente.cantCuotas
        expediente.fechaPagoPrimerCta=updateExpediente.fechaPagoPrimerCta
        expediente.fechaPagoUltimaCta=updateExpediente.fechaPagoUltimaCta
        
        expediente.idInspector=updateExpediente.idInspector
        expediente.idEstadoInspeccion=updateExpediente.idEstadoInspeccion

        expediente.idUsuarioModificar = updateExpediente.idUsuarioModificar
        expediente.fechaUltimaMod=updateExpediente.fechaUltimaMod

        #Validar que no se haya ingresado un nro. de expediente de mesa de entrada con el nro y año ingresado
        expedientesMesaEntrada = expediente_repo.get_by_anioNroExpedienteMesaEntrada(self.session, updateExpediente.idExpediente, updateExpediente.anioMesaEntrada, updateExpediente.nroExpedienteMesaEntrada)
        
        if len(expedientesMesaEntrada) > 0:
            return "expMesaEntradaExiste"
        
        return expediente_repo.update(self.session, expediente, tipos_obras, idEstadoExpediente, idEstadoExpNuevo,propietarios_data, profesionales_data,  propietarios_eliminados, profesionales_eliminados)        

    def reactivar_expediente(
        self,
        expediente_update: ExpedienteModel,
        idEstadoExpedienteNuevo: int,
        tipos_obras: set[int],
        propietarios_data: list[dict],
        profesionales_data: list[dict],
        propietarios_eliminados: list[dict],
        profesionales_eliminados: list[dict]
    ):

        expediente = expediente_repo.get_by_id(
            self.session,
            expediente_update.idExpediente
        )

        if not expediente:
            return "noExiste"

        ultimo_ciclo = expediente_repo.obtener_ultimo_ciclo(
            self.session,
            expediente_update.idExpediente
        )

        if not ultimo_ciclo:
            return "sinCiclo"

        if ultimo_ciclo.fechaFin is None:
            return "cicloNoFinalizado"

        if not tipos_obras:
            return "sinTiposObra"

        return expediente_repo.reactivar(
            self.session,
            expediente_update,
            idEstadoExpedienteNuevo,
            tipos_obras,
            propietarios_data,
            profesionales_data,
            propietarios_eliminados,
            profesionales_eliminados
        )

    def archivar_expediente(
        self,
        idExpediente: int,
        idUsuario: int,
        observacion: Optional[str] = None
    ):
        return expediente_repo.archivar_ciclo_actual(
            self.session,
            idExpediente,
            idUsuario,
            observacion
        )   
            
    def eliminar_expediente(self, id: int) -> bool:
        expediente = expediente_repo.get_by_id(self.session, id)
        if not expediente:
            return False
        
        expediente_repo.delete(self.session, expediente)
        return True
    
    def _armar_resumen_expediente(self, exp: ExpedienteModel) -> dict:
        ultimo_estado_id = None
        ultimo_estado_nombre = "Sin estado"

        ciclo_actual = None
        if exp.ciclos:
            ciclos_sin_finalizar = [c for c in exp.ciclos if c.fechaFin is None]
            if ciclos_sin_finalizar:
                ciclo_actual = max(ciclos_sin_finalizar, key=lambda c: c.fechaInicio)
            else:
                ciclos_finalizados = [c for c in exp.ciclos if c.fechaFin is not None]
                if ciclos_finalizados:
                    ciclo_actual = max(ciclos_finalizados, key=lambda c: c.fechaInicio)

        if ciclo_actual and ciclo_actual.estados:
            ultimo_rel = max(ciclo_actual.estados, key=lambda e: e.fechaCambioEstado)
            ultimo_estado_id = ultimo_rel.idEstadoExpediente
            ultimo_estado_nombre = ultimo_rel.estado.nombre if ultimo_rel.estado else "Sin estado"
        elif exp.estados:
            ultimo_rel = max(exp.estados, key=lambda e: e.fechaCambioEstado)
            ultimo_estado_id = ultimo_rel.idEstadoExpediente
            ultimo_estado_nombre = ultimo_rel.estado.nombre if ultimo_rel.estado else "Sin estado"

        if ciclo_actual and ciclo_actual.tipos:
            tipos_obra_ids = [t.idTipoObra for t in ciclo_actual.tipos]
        else:
            tipos_obra_ids = [t.idTipoObra for t in exp.tipos] if exp.tipos else []

        propietarios_activos = [p for p in exp.propietarios if p.fechaFin is None]
        propietario_principal = ""
        for p in propietarios_activos or exp.propietarios:
            if p.figuraPpal == 1:
                propietario_principal = f"{p.propietario.apellido}, {p.propietario.nombre}"
                break

        en_archivo = (
            ciclo_actual is not None
            and ciclo_actual.fechaFin is not None
            and ciclo_actual.fechaArchivo is not None
            and ciclo_actual.fechaRecuperacion is None
        )
        fecha_archivo = (
            ciclo_actual.fechaArchivo.strftime('%d/%m/%Y %H:%M')
            if ciclo_actual and ciclo_actual.fechaArchivo
            else None
        )
        observacion_archivo = (
            ciclo_actual.observacionArchivo
            if ciclo_actual and ciclo_actual.observacionArchivo
            else ""
        )

        return {
            "expediente": exp,
            "ultimo_estado_id": ultimo_estado_id,
            "ultimo_estado_nombre": ultimo_estado_nombre,
            "tiposObra": tipos_obra_ids,
            "propietarioPrincipal": propietario_principal,
            "idCiclo": ciclo_actual.idCiclo if ciclo_actual else None,
            "cicloActivo": (ciclo_actual is not None and ciclo_actual.fechaFin is None),
            "esFinalizado": (ultimo_estado_id == ESTADOEXPEDIENTE_FINALIZADO),
            "enArchivo": en_archivo,
            "fechaArchivo": fecha_archivo,
            "observacionArchivo": observacion_archivo
        }

    def buscar_expedientes( self, nroExpedienteMesaEntrada=None, anio=None, nro_partida=None, propietario=None, idTipoExpediente=None, idEstadoExpediente=None, fechaDesde=None, fechaHasta=None, enArchivo=None):

        expedientes = expediente_repo.buscar_expedientes(self.session, nroExpedienteMesaEntrada, anio, nro_partida, propietario, idTipoExpediente, idEstadoExpediente, fechaDesde, fechaHasta, enArchivo)

        return [self._armar_resumen_expediente(exp) for exp in expedientes]
    
    def buscar_expedientesProfesional( self, nroExpedienteMesaEntrada=None, anio=None, nro_partida=None, propietario=None, idProfesional=None, idTipoExpediente=None, idEstadoExpediente=None, fechaDesde=None, fechaHasta=None, enArchivo=None):

        expedientes = expediente_repo.buscar_expedientesProfesional(self.session, nroExpedienteMesaEntrada, anio, nro_partida, propietario, idProfesional, idTipoExpediente, idEstadoExpediente, fechaDesde, fechaHasta, enArchivo)

        return [self._armar_resumen_expediente(exp) for exp in expedientes]

    def buscar_expedientes_archivados(
        self,
        nroExpedienteMesaEntrada=None,
        anio=None,
        nro_partida=None,
        propietario=None,
        idTipoExpediente=None,
        observacionArchivo=None,
        fechaArchivoDesde=None,
        fechaArchivoHasta=None
    ):
        expedientes = expediente_repo.buscar_expedientes_archivados(
            self.session,
            nroExpedienteMesaEntrada,
            anio,
            nro_partida,
            propietario,
            idTipoExpediente,
            observacionArchivo,
            fechaArchivoDesde,
            fechaArchivoHasta
        )

        resultado = []
        for exp in expedientes:
            resumen = self._armar_resumen_expediente(exp)
            ciclo_actual = expediente_repo._obtener_ultimo_ciclo_cargado(exp)
            resumen["usuarioArchivo"] = (
                ciclo_actual.usuario_archivo.usuario
                if ciclo_actual and ciclo_actual.usuario_archivo
                else "-"
            )
            resumen["fechaArchivoCorta"] = (
                ciclo_actual.fechaArchivo.strftime('%d/%m/%Y')
                if ciclo_actual and ciclo_actual.fechaArchivo
                else ""
            )
            resumen["nroCiclo"] = ciclo_actual.nroCiclo if ciclo_actual else None
            resultado.append(resumen)

        return resultado

    def buscar_expedientes_historicos(
        self,
        nroExpedienteMesaEntrada=None,
        anio=None,
        nro_partida=None,
        propietario=None,
        idTipoExpediente=None,
        idEstadoExpediente=None,
        enArchivo=None
    ):
        expedientes = expediente_repo.buscar_expedientes_historicos(
            self.session,
            nroExpedienteMesaEntrada=nroExpedienteMesaEntrada,
            anio=anio,
            nro_partida=nro_partida,
            propietario=propietario,
            idTipoExpediente=idTipoExpediente,
            idEstadoExpediente=idEstadoExpediente,
            enArchivo=enArchivo
        )

        return [self._armar_resumen_expediente(exp) for exp in expedientes]
    

    def buscar_historialEstadosExpediente(
        self,
        nroExpedienteMesaEntrada=None,
        anio=None,
        nro_partida=None,
        propietario=None,
        idTipoExpediente=None,
        enArchivo=None
    ):

        expedientes = expediente_repo.buscar_historialEstadosExpediente(self.session, nroExpedienteMesaEntrada, anio, nro_partida, propietario, idTipoExpediente, enArchivo)

        historial = []

        for exp in expedientes:
            ciclo_actual = None
            if exp.ciclos:
                ciclos_abiertos = [c for c in exp.ciclos if c.fechaFin is None]
                ciclo_actual = (
                    max(ciclos_abiertos, key=lambda c: c.fechaInicio)
                    if ciclos_abiertos
                    else max(exp.ciclos, key=lambda c: c.fechaInicio)
                )

            en_archivo = (
                ciclo_actual is not None
                and ciclo_actual.fechaFin is not None
                and ciclo_actual.fechaArchivo is not None
                and ciclo_actual.fechaRecuperacion is None
            )
            fecha_archivo = (
                ciclo_actual.fechaArchivo.strftime('%d/%m/%Y %H:%M')
                if ciclo_actual and ciclo_actual.fechaArchivo
                else None
            )
            observacion_archivo = (
                ciclo_actual.observacionArchivo
                if ciclo_actual and ciclo_actual.observacionArchivo
                else ""
            )

            estados_ordenados = sorted(
                exp.estados,
                key=lambda x: x.fechaCambioEstado,
                reverse=True
            )

            for estado_rel in estados_ordenados:

                historial.append({
                    "idExpediente": exp.idExpediente,
                    "nroExpediente": exp.nroExpedienteMesaEntrada,
                    "anio": exp.anioMesaEntrada,
                    "nroLegajo": exp.nroLegajo,
                    "nroExpedienteAsignado": exp.nroExpediente,
                    "anioExpediente": exp.anioExpediente,
                    "nroPermiso": exp.nroPermiso,
                    "anioPermiso": exp.anioPermiso,
                    "boolHistorico": bool(exp.boolHistorico),
                    "estado": estado_rel.estado.nombre,
                    "colorBadge": estado_rel.estado.colorBadge,
                    "idEstadoExpediente": estado_rel.idEstadoExpediente,
                    "enArchivo": en_archivo,
                    "fechaArchivo": fecha_archivo,
                    "observacionArchivo": observacion_archivo,
                    "fecha": (
                        estado_rel.fechaCambioEstado.strftime("%d/%m/%Y %H:%M")
                        if estado_rel.fechaCambioEstado
                        else ""
                    ),
                    "usuario": (
                        estado_rel.usuario.usuario
                        if estado_rel.usuario
                        else ""
                    )
                })

        return historial
    
    def obtener_estadisticas_estados(self, fechaDesde=None, fechaHasta=None):
        
        return expediente_repo.estadistica_expedientesXEstados(self.session,  fechaDesde, fechaHasta)

        