from fastapi import APIRouter, Depends, Form, Request
from typing import List,Optional
from sqlmodel import Session
from fastapi.responses import JSONResponse
from config.conexion import get_session
from fastapi.templating import Jinja2Templates
from datetime import datetime, date
from fastapi import status
from fastapi import BackgroundTasks
from fastapi import UploadFile, File

import json

from models.expediente_model import ExpedienteModel

from services.expediente_service import ExpedienteService
from services.profesional_service import ProfesionalService
from services.tipoObra_service import TipoObraService
from services.tipoPago_service import TipoPagoService
from services.estadoExpediente_service import EstadoExpedienteService
from services.tipoExpediente_service import TipoExpedienteService 
from services.notificacionMail_service import enviarMailSegunEstado
from services.estadoInspeccion_service import EstadoInspeccionService
from services.inspector_service import InspectorService

from utils.profesional import procesar_profesionales
from utils.propietario import procesar_propietarios

from services.oracle_service import OracleService

from collections import OrderedDict

router = APIRouter()

templates = Jinja2Templates(directory="templates")

#Estado Expediente
ESTADO_DERECHO_CONSTRUCCION_PAGO = 7     # "DERECHOS DE CONSTRUCCIÓN PAGO"
ESTADO_DER_CONTRUCCION_APAGAR = 6        # "DERECHOS DE CONSTRUCCIÓN A PAGAR"
ESTADO_EXPEDIENTE_FINALIZADO = 8         # "FINALIZADO" 

#Tipo de Obra
A_CONSTRUIR = 1       # "A_CONSTRUIR"
RBC_A_CONSTRUIR = 3   # "R.B.C. A CONSTRUIR"
A_DEMOLER = 6         # "A DEMOLER" 


def _obtener_emails_profesional_principal(session: Session, resultado_profesionales: dict) -> list[str]:
    """Obtiene todas las cuentas de mail cargadas en BD (email y emailAlternativo) del profesional principal."""
    prof_ppal = resultado_profesionales.get("profesional_principal") or {}
    id_prof = prof_ppal.get("idProfesional")

    if id_prof:
        prof_db = ProfesionalService(session).obtener_profesional_por_id(id_prof)
        if prof_db:
            return [
                correo
                for correo in (prof_db.email, prof_db.emailAlternativo)
                if correo and str(correo).strip()
            ]

    email_form = resultado_profesionales.get("emailProfesional")
    return [email_form] if email_form else []
  

# ------------------------------------
# VALIDAR PARTIDA (AJAX) CONTRA RAFAM
# ------------------------------------
@router.get("/validar_partida")
async def validar_partida(nroPartida: str):

    resultado = OracleService.obtener_partida(nroPartida)

    if not resultado["existe"]:
        return {
            "existe": False,
            "mensaje": f"La partida {nroPartida} no existe en RAFAM."
        }

    return {
        "existe": True,
        "datos": resultado["datos"]
    }

# -------------------------------
# LISTAR EXPEDIENTES
# -------------------------------
@router.get("/expedientes", response_model=List[ExpedienteModel])
async def get_expedientes( request: Request, 
    anio: Optional[int] = None,   #Paginacion por anio
    session: Session = Depends(get_session)
    ):
                
    service = ExpedienteService(session)  # instanciás la clase
    expedientes = service.listar_expedientes()  #  usás el método de instancia

    # -----------------------------------------
    # AÑOS EXISTENTES EN LA BASE
    # -----------------------------------------
    #Armo los años para la paginacion,ej: anios = [2026, 2025, 2023, 2020]
    anios = sorted(
        {
            item["expediente"].anioMesaEntrada
            for item in expedientes
            if item["expediente"].anioMesaEntrada is not None
        },
        reverse=True
    )

    # -----------------------------------------
    # AÑO ACTUAL - Determinar que año es el seleccionado en la paginacion.
    # -----------------------------------------
    if anio is None and anios:
        anio_actual = anios[0]
    else:
        anio_actual = anio

    # -----------------------------------------
    # EXPEDIENTES DEL AÑO SELECCIONADO
    # -----------------------------------------
    expedientes_anio = [
        item
        for item in expedientes
        if item["expediente"].anioMesaEntrada == anio_actual
    ]

    service = TipoExpedienteService(session)  #  instanciás la clase
    tiposExpedientes = service.listar_tipoExpedientes()  #  usás el método de instancia

    service = TipoObraService(session)  #  instanciás la clase
    tipoObras = service.listar_tipoObras()  #  usás el método de instancia

    service = TipoPagoService(session)  #  instanciás la clase
    tipoPagos = service.listar_TipoPagos()  #  usás el método de instancia

    service = ProfesionalService(session)  #  instanciás la clase
    profesionales = service.listar_profesionales()  #  usás el método de instancia

    service = EstadoExpedienteService(session)  #  instanciás la clase
    estadosExpedientes = service.listar_estados()  # usás el método de instancia

    service = InspectorService(session)  #  instanciás la clase
    inspectores = service.listar_inspectores()  # usás el método de instancia

    service = EstadoInspeccionService(session)  #  instanciás la clase
    estadosInspecciones = service.listar_estados()  # usás el método de instancia
    
    return templates.TemplateResponse("listar_expedientes.html", { 
        "request": request,
        "expedientes": expedientes_anio,
        "total_registros": len(expedientes_anio),
        "anios": anios,
        "anio_actual": anio_actual,
        "tiposExpedientes": tiposExpedientes,
        "tiposObras": tipoObras,
        "tiposPagos": tipoPagos,
        "profesionales": profesionales,
        "estadosExpedientes": estadosExpedientes,
        "inspectores": inspectores,
        "estadosInspecciones": estadosInspecciones
    })

# -------------------------------
# LISTAR EXPEDIENTES FINALIZADOS
# -------------------------------
@router.get("/expedientesFinalizados", response_model=List[ExpedienteModel])
async def get_expedientes( request: Request, 
    anio: Optional[int] = None,   #Paginacion por anio
    session: Session = Depends(get_session)
    ):
                
    service = ExpedienteService(session)  # instanciás la clase
    expedientes = service.listar_expedientes()  #  usás el método de instancia

    # -----------------------------------------
    # AÑOS EXISTENTES EN LA BASE
    # -----------------------------------------
    #Armo los años para la paginacion,ej: anios = [2026, 2025, 2023, 2020]
    anios = sorted(
        {
            item["expediente"].anioMesaEntrada
            for item in expedientes
            if item["expediente"].anioMesaEntrada is not None
        },
        reverse=True
    )

    # -----------------------------------------
    # AÑO ACTUAL - Determinar que año es el seleccionado en la paginacion.
    # -----------------------------------------
    if anio is None and anios:
        anio_actual = anios[0]
    else:
        anio_actual = anio

    # -----------------------------------------
    # EXPEDIENTES DEL AÑO SELECCIONADO
    # -----------------------------------------
    expedientes_anio = [
        item
        for item in expedientes
        if item["expediente"].anioMesaEntrada == anio_actual
    ]

    service = TipoExpedienteService(session)  #  instanciás la clase
    tiposExpedientes = service.listar_tipoExpedientes()  #  usás el método de instancia

    service = TipoObraService(session)  #  instanciás la clase
    tipoObras = service.listar_tipoObras()  #  usás el método de instancia

    service = TipoPagoService(session)  #  instanciás la clase
    tipoPagos = service.listar_TipoPagos()  #  usás el método de instancia

    service = ProfesionalService(session)  #  instanciás la clase
    profesionales = service.listar_profesionales()  #  usás el método de instancia

    service = EstadoExpedienteService(session)  #  instanciás la clase
    estadosExpedientes = service.listar_estados()  # usás el método de instancia

    service = InspectorService(session)  #  instanciás la clase
    inspectores = service.listar_inspectores()  # usás el método de instancia

    service = EstadoInspeccionService(session)  #  instanciás la clase
    estadosInspecciones = service.listar_estados()  # usás el método de instancia
    
    return templates.TemplateResponse("listar_expedientesFinalizados.html", { 
        "request": request,
        "expedientes": expedientes_anio,
        "total_registros": len(expedientes_anio),
        "anios": anios,
        "anio_actual": anio_actual,
        "tiposExpedientes": tiposExpedientes,
        "tiposObras": tipoObras,
        "tiposPagos": tipoPagos,
        "profesionales": profesionales,
        "estadosExpedientes": estadosExpedientes,
        "inspectores": inspectores,
        "estadosInspecciones": estadosInspecciones
    })

# ---------------------------------------
# OBTENER PROPIETARIOS DE UN EXPEDIENTE
# ---------------------------------------
#Retorna solo los propietarios de un expediente determinado. Relacion N a N
@router.get("/expediente/{idExpediente}/propietarios")
def get_propietarios_expediente(idExpediente: int, session: Session = Depends(get_session)):
    service = ExpedienteService(session)
    return service.get_propietarios(idExpediente)

# ---------------------------------------
# OBTENER PROFESIONALES DE UN EXPEDIENTE
# ---------------------------------------
#Retorna solo los propietarios de un expediente determinado. Relacion N a N
@router.get("/expediente/{idExpediente}/profesionales")
def get_profesionales_expediente(idExpediente: int, session: Session = Depends(get_session)):
    service = ExpedienteService(session)
    return service.get_profesionales(idExpediente)

# ---------------------------------------
# OBTENER ESTADOS DE UN EXPEDIENTE
# ---------------------------------------
# Retorna solo los estados de un expediente determinado y ciclo.
# Relacion N a N
@router.get("/expediente/{idExpediente}/estados/{idCiclo}")
def get_estados_expediente(idExpediente: int, idCiclo: int, session: Session = Depends(get_session)):
    service = ExpedienteService(session)
    return service.get_estados(idExpediente, idCiclo)   

# ---------------------------------------
# OBTENER HISTORIAL COMPLETO DEL EXPEDIENTE
# ---------------------------------------
@router.get("/expediente/{idExpediente}/historial")
def get_historial_expediente(idExpediente: int, session: Session = Depends(get_session)):
    service = ExpedienteService(session)
    return service.get_historial_expediente(idExpediente)     

# -------------------------------
# AGREGAR EXPEDIENTE (GET)
# -------------------------------
@router.get("/agregar_expediente", response_model=ExpedienteModel)
async def agregar_expediente_get(request: Request, session: Session = Depends(get_session)):
     return templates.TemplateResponse("agregar_expediente.html",{"request":request})

# -------------------------------
# AGREGAR EXPEDIENTE (POST)
# ------------------------------- 
# Para el procesamiento de Propietarios y Profesionales
# se utilizan los módulos:
#
#   - util/propietario.py
#   - util/profesional.py
#
# con el objetivo de centralizar validaciones, parseos y operaciones reutilizables.
@router.post("/agregar_expediente", response_model=ExpedienteModel)
async def agregar_expediente_post(
    request: Request,
    background_tasks: BackgroundTasks,
    idTipoExpediente : int =  Form(...),
    anioMesaEntrada : int = Form(...),
    nroExpedienteMesaEntrada: str = Form(...),
    nroPartida : str = Form(...),
    catastroRafamHidden : Optional[str] = Form(None),
    sucesion : int = Form(...),
    idEstadoExpediente : int =  Form(...),
    idTipoPago : Optional[int] = Form(None),
    fechaPagoContado : Optional[date] = Form(None),
    cantCuotas: Optional[int] = Form(None),
    fechaPagoPrimerCta: Optional[date] = Form(None),
    fechaPagoUltimaCta: Optional[date] = Form(None),
    observaciones: Optional[str] = Form(None),
    boletaPagoPdf: Optional[UploadFile] = File(None),
    idInspector: Optional[int] = Form(None),
    idEstadoInspeccion: Optional[int] = Form(None),
    idFila : int = Form(...),  # cantPropietarios
    idFilaProf : int = Form(...),  # cantProfesionales

    # JSON con los tipos de obra seleccionados
    idTipoObra: str = Form(...),

    session: Session = Depends(get_session)
    ):
        service = ExpedienteService(session)  
        
        fechaUltimaMod = datetime.now()

        #--------------------------
        # Procesar TIPOS DE OBRA (VIENEN COMO JSON STRING generado a partir de los checkbox)
        #--------------------------
        lista_tiposObras = [int(x) for x in json.loads(idTipoObra)]

        if not lista_tiposObras:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": "Debe seleccionar al menos un Tipo de Obra"}
            )
       
        form = await request.form()

        adjuntoBoletaPagoPdf = None

        # ------------------------------
        # VALIDACIÓN BOLETA DE PAGO PDF
        # ------------------------------
        if idEstadoExpediente == ESTADO_DER_CONTRUCCION_APAGAR:
            # 1. Debe existir archivo
            if boletaPagoPdf is None:
                return JSONResponse(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    content={"error": "Para el estado: DERECHO DE CONTRUCCION A PAGAR debe adjuntar un archivo PDF."}
                )

            # 2. Debe ser PDF
            if boletaPagoPdf.content_type != "application/pdf":
                return JSONResponse(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    content={"error": "El archivo a adjuntar de la Boleta de Pago debe ser un PDF."}
                )

            # 3. Validar tamaño SIN romper el stream
            contenido = await boletaPagoPdf.read()

            if len(contenido) > 5 * 1024 * 1024:
                return JSONResponse(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    content={"error": "El archivo adjunto correspondiente a la Boleta de Pago supera los 5MB"}
                )

            # Volver al inicio del stream
            await boletaPagoPdf.seek(0)
            # Guardar el contenido para pasarlo como dict (diccionario) ya que lo hemos leido
            adjuntoBoletaPagoPdf = boletaPagoPdf
        else:
            adjuntoBoletaPagoPdf = None
     
        # -------------------------
        # Procesar PROPIETARIOS
        # -------------------------
        lista_propietarios_form = [
            form.get(f"prop{i}", "").strip()
            for i in range(1, idFila + 1)
        ]

        resultado_propietarios = procesar_propietarios(lista_propietarios_form, request.session["user_id"])

        if "error" in resultado_propietarios:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": resultado_propietarios["error"]}
            )

        valoresPropietarios = (resultado_propietarios["valoresPropietarios"])
        propietario_principal = (resultado_propietarios["propietarioPrincipal"])
        emailPropietario = (resultado_propietarios["emailPropietario"])
        celularPropietario = (resultado_propietarios["celularPropietario"])

        # -------------------------
        # Procesar PROFESIONALES
        # -------------------------
        lista_profesionales_form = [
            form.get(f"prof{i}", "").strip()
            for i in range(1, idFilaProf + 1)
        ]

        resultado_profesionales = procesar_profesionales(lista_profesionales_form)

        if "error" in resultado_profesionales:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": resultado_profesionales["error"]}
            )

        valoresExpedientesProfesionales = (resultado_profesionales["valoresProfesionales"])
        emailProfesional = _obtener_emails_profesional_principal(session, resultado_profesionales)

        #--------------------------------------------------------------------------------
        # VALIDAR PARTIDA EN ORACLE - Se vuelve a validar antes de agregar el expediente
        # existe_partida = OracleService.existe_partida(nroPartida)
        #--------------------------------------------------------------------------------
        resultado = OracleService.obtener_partida(nroPartida)

        if not resultado["existe"] :
            catastroRafamHidden = ""
     
        #----------------------------------------------------
        # Procesar EXPEDIENTE
        #----------------------------------------------------
        # Generar nros automaticos

        #Generando el nro de Legajo en forma automática por año de mesa de entrada
        anioMesaEntrada = int(anioMesaEntrada) if anioMesaEntrada else None
        #Armar nro de legajo....debe ser consecutivos por año. 
        nroLegajo = service.obtener_proximo_nro_legajo(anioMesaEntrada)
    
        #Generando el nro de Expediente en forma automática por año actual solo cuando el estado seleccionado sea 7
        #Verificar estado Expediente
        nuevo_nroExpediente = None
        anioActual = None
        
        if idEstadoExpediente == ESTADO_DERECHO_CONSTRUCCION_PAGO: #DERECHO CONTRUCCION PAGO
            anioActual = datetime.now().year
            nuevo_nroExpediente = service.obtener_proximo_nro_expediente(anioActual)

        # Generando el nro de Permiso en forma automática por año actual, solo cuando el Tipo de Obra sea 1,6 o 3.
        # Tipo 1 -> solo si el estado es DERECHO_CONSTRUCCION_PAGO
        # Tipo 3 y 6 -> siempre
        nuevo_nroPermiso = None
        anio = None

        tipos_obras = set(lista_tiposObras)

       # Caso Tipo de Obra 1 + estado específico
        if 1 in tipos_obras and idEstadoExpediente == ESTADO_DERECHO_CONSTRUCCION_PAGO:
            anio = datetime.now().year
            nuevo_nroPermiso = service.obtener_proximo_nro_permiso(anio)
        # Caso Tipo de Obra 3 o 6
        elif tipos_obras & {3, 6} and idEstadoExpediente == ESTADO_DERECHO_CONSTRUCCION_PAGO:
            anio = datetime.now().year
            nuevo_nroPermiso = service.obtener_proximo_nro_permiso(anio)

        nuevo_expediente = ExpedienteModel(
            idTipoExpediente=idTipoExpediente,
            nroLegajo=nroLegajo,
            nroExpediente=nuevo_nroExpediente,
            anioExpediente=anioActual,
            nroPermiso=nuevo_nroPermiso,
            anioPermiso=anio,
            anioMesaEntrada=anioMesaEntrada,
            nroExpedienteMesaEntrada=nroExpedienteMesaEntrada,
            nroPartida=nroPartida,
            catastroRafam = catastroRafamHidden,
            sucesion=sucesion,
            idTipoPago=idTipoPago,
            fechaPagoContado=fechaPagoContado,
            cantCuotas=cantCuotas,
            fechaPagoPrimerCta=fechaPagoPrimerCta,
            fechaPagoUltimaCta=fechaPagoUltimaCta,
            observaciones=observaciones,
            idInspector=idInspector,
            idestadoInspeccion=idEstadoInspeccion,
            idUsuarioCrear=request.session["user_id"],
            idUsuarioModificar=request.session["user_id"],
            fechaUltimaMod=fechaUltimaMod  
        )
        
        exito = service.crear_expediente(nuevo_expediente, idEstadoExpediente, lista_tiposObras, valoresPropietarios, valoresExpedientesProfesionales)  
                            
        if "/" not in exito:
            # No contiene "/"
            parte1=""
        else:
            # Contiene "/"
            parte1, parte2 = exito.split("/")

        if parte1 == "duplicado":
            return JSONResponse(
                status_code=status.HTTP_409_CONFLICT,
                content={"error": "El Cuil/Cuit " + parte2 + " ingresado ya se encuentra asignado a un Propietario registrado pero el Apellido no coincide con el registrado. Verifique la información."}
            )
        elif exito == "expMesaEntradaExiste":
            return JSONResponse(
                    status_code=status.HTTP_409_CONFLICT,
                    content={"error": "Para el Nro. y año de Expediente de Mesa de Entrada ya figura un Expediente ingresado. Verifique la información."}
                )
        else:
            # Enviar correo una vez agregado el expediente y sus relaciones
            # Tomo el propietario ppal para enviar los datos
            emailPropietario = propietario_principal.email
            celularPropietario = f"{propietario_principal.areaCelular}-{propietario_principal.nroCelular}" 

            resultado_mail = await enviarMailSegunEstado(idEstadoExpediente, nuevo_expediente, background_tasks, emailPropietario, celularPropietario, emailProfesional, adjuntoBoletaPagoPdf)
                       
            return JSONResponse(
                status_code=status.HTTP_200_OK,
                content={"message": "El Expediente se ha agregado exitosamente.",
                         "mail": resultado_mail
                        }
            )

# -------------------------------
# AGREGAR EXPEDIENTE HISTORICO (POST)
# ------------------------------- 
# Para el procesamiento de Propietarios y Profesionales
# se utilizan los módulos:
#
#   - util/propietario.py
#   - util/profesional.py
#
# con el objetivo de centralizar validaciones, parseos y operaciones reutilizables.
@router.post("/agregar_expedienteHistorico", response_model=ExpedienteModel)
async def agregar_expedienteHistorico_post(
    request: Request,
    nroLegajoHistorico: str = Form(...),
    anioExpedienteHistorico : Optional[int] = Form(None),
    nroExpedienteHistorico : Optional[str] = Form(None),
    anioPermisoHistorico : Optional[int] = Form(None),
    nroPermisoHistorico : Optional[str] = Form(None),
    idTipoExpedienteHistorico : int =  Form(...),
    anioMesaEntradaHistorico : int = Form(...),
    nroExpedienteMesaEntradaHistorico : Optional[str] = Form(None),
    nroPartidaHistorico : Optional[str] = Form(None),
    catastroRafamHiddenHistorico : Optional[str] = Form(None),
    sucesionHistorico : Optional[int] = Form(None),
    idTipoPagoHistorico : Optional[int] = Form(None),
    fechaPagoContadoHistorico : Optional[date] = Form(None),
    cantCuotasHistorico : Optional[int] = Form(None),
    fechaPagoPrimerCtaHistorico : Optional[date] = Form(None),
    fechaPagoUltimaCtaHistorico : Optional[date] = Form(None),
    observacionesHistorico : Optional[str] = Form(None),
    #boletaPagoPdfHistorico : Optional[UploadFile] = File(None),
    idInspectorHistorico : Optional[int] = Form(None),
    idEstadoInspeccionHistorico : Optional[int] = Form(None),
    idFilaHistorico : int = Form(...),  # cantPropietarios
    idFilaProfHistorico : int = Form(...),  # cantProfesionales

    # JSON con los tipos de obra seleccionados
    idTipoObraHistorico : str = Form(...),
    idEstadoExpedienteJSONHistoricoHidden : str =  Form(...),
        
    session: Session = Depends(get_session)
    ):
        service = ExpedienteService(session)  
        
        fechaUltimaMod = datetime.now()

        #--------------------------
        # Procesar TIPOS DE OBRA (VIENEN COMO JSON STRING generado a partir de los checkbox)
        #--------------------------
        lista_tiposObras = [int(x) for x in json.loads(idTipoObraHistorico)]

        if not lista_tiposObras:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": "Debe seleccionar al menos un Tipo de Obra"}
            )

        '''print("=========================================================lista_tiposObras!!!: ")
        print(json.dumps(lista_tiposObras, indent=4, ensure_ascii=False))
        print("=========================================================lista_tiposObras!!!: ")
        '''

        #--------------------------
        # Procesar TIPOS DE ESTADOS (VIENEN COMO JSON STRING generado a partir de los checkbox)
        #--------------------------
        lista_estados = [int(x) for x in json.loads(idEstadoExpedienteJSONHistoricoHidden)]
        
        if not lista_estados:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": "Debe seleccionar al menos un Estado"}
            )
       
        form = await request.form()

        # -------------------------
        # Procesar PROPIETARIOS
        # -------------------------
        lista_propietarios_form = [
            form.get(f"propHistorico{i}", "").strip()
            for i in range(1, idFilaHistorico + 1)
        ]

        resultado_propietarios = procesar_propietarios(lista_propietarios_form, request.session["user_id"])

        if "error" in resultado_propietarios:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": resultado_propietarios["error"]}
            )

        valoresPropietarios = (resultado_propietarios["valoresPropietarios"])
        
        # -------------------------
        # Procesar PROFESIONALES
        # -------------------------
        lista_profesionales_form = [
            form.get(f"profHistorico{i}", "").strip()
            for i in range(1, idFilaProfHistorico + 1)
        ]

        resultado_profesionales = procesar_profesionales(lista_profesionales_form)

        if "error" in resultado_profesionales:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": resultado_profesionales["error"]}
            )

        valoresExpedientesProfesionales = (resultado_profesionales["valoresProfesionales"])
        
        #--------------------------------------------------------------------------------
        # VALIDAR PARTIDA EN ORACLE - Se vuelve a validar antes de agregar el expediente
        # existe_partida = OracleService.existe_partida(nroPartida)
        #--------------------------------------------------------------------------------
        resultado = OracleService.obtener_partida(nroPartidaHistorico)
        
        if not resultado["existe"] :
            catastroRafamHiddenHistorico = ""
        
        #----------------------------------------------------
        # Procesar EXPEDIENTE
        #----------------------------------------------------
        anioMesaEntrada = int(anioMesaEntradaHistorico) if anioMesaEntradaHistorico else None

        #Generando el nro de Expediente en forma automática por año actual solo cuando es estado seleccionado sea 7
        #Verificar estado Expediente
        if ESTADO_DERECHO_CONSTRUCCION_PAGO not in lista_estados:
            nroExpedienteHistorico = None
            anioExpedienteHistorico = None
        
        tipos_obras = set(lista_tiposObras)

        #Caso Tipo de Obra 1 + estado específico
        if 1 in tipos_obras and ESTADO_DERECHO_CONSTRUCCION_PAGO not in lista_estados:
            nroPermisoHistorico = None
            anioPermisoHistorico = None
        # Caso Tipo de Obra 3 o 6
        elif not tipos_obras & {3, 6}:
            nroPermisoHistorico = None
            anioPermisoHistorico = None
            
        nuevo_expediente = ExpedienteModel(
            idTipoExpediente=idTipoExpedienteHistorico,
            nroLegajo=nroLegajoHistorico,
            nroExpediente=nroExpedienteHistorico,
            anioExpediente=anioExpedienteHistorico,
            nroPermiso=nroPermisoHistorico,
            anioPermiso=anioPermisoHistorico,
            anioMesaEntrada=anioMesaEntrada,
            nroExpedienteMesaEntrada=nroExpedienteMesaEntradaHistorico,
            nroPartida=nroPartidaHistorico,
            catastroRafam = catastroRafamHiddenHistorico,
            sucesion=sucesionHistorico,
            idTipoPago=idTipoPagoHistorico,
            fechaPagoContado=fechaPagoContadoHistorico,
            cantCuotas=cantCuotasHistorico,
            fechaPagoPrimerCta=fechaPagoPrimerCtaHistorico,
            fechaPagoUltimaCta=fechaPagoUltimaCtaHistorico,
            observaciones=observacionesHistorico,
            idInspector=idInspectorHistorico,
            idestadoInspeccion=idEstadoInspeccionHistorico,
            idUsuarioCrear=request.session["user_id"],
            idUsuarioModificar=request.session["user_id"],
            fechaUltimaMod=fechaUltimaMod,
            boolHistorico=True  
        )
        
        exito = service.crear_expedienteHistorico(nuevo_expediente, lista_estados, lista_tiposObras, valoresPropietarios, valoresExpedientesProfesionales)  
                            
        if "/" not in exito:
            # No contiene "/"
            parte1=""
        else:
            # Contiene "/"
            parte1, parte2 = exito.split("/")

        if parte1 == "duplicado":
            return JSONResponse(
                status_code=status.HTTP_409_CONFLICT,
                content={
                    "error": (
                        f"El Cuil/Cuit {parte2} ingresado ya se encuentra asignado "
                        "a un Propietario registrado pero el Apellido no coincide "
                        "con el registrado. Verifique la información."
                    )
                }
            )
        elif exito == "expMesaEntradaExiste":
            return JSONResponse(
                    status_code=status.HTTP_409_CONFLICT,
                    content={"error": "Para el Nro. y año de Expediente de Mesa de Entrada ya figura un Expediente ingresado. Verifique la información."}
            )
        elif exito == "expLegajoExiste":
            return JSONResponse(
                    status_code=status.HTTP_409_CONFLICT,
                    content={"error": "Para el Nro. de Legajo ya figura un Expediente ingresado para el año correspondiente al de Mesa de Entrada. Verifique la información."}
            )
        elif exito == "expExpedienteExiste":
            return JSONResponse(
                    status_code=status.HTTP_409_CONFLICT,
                    content={"error": "Para el Nro. y año de Expediente ya figura un Expediente ingresado. Verifique la información."}
            )
        elif exito == "expPermisoExiste":
            return JSONResponse(
                    status_code=status.HTTP_409_CONFLICT,
                    content={"error": "Para el Nro. y año de Permiso ya figura un Expediente ingresado. Verifique la información."}
            )                
        else:         
            return JSONResponse(
                status_code=status.HTTP_200_OK,
                content={"message": "El Expediente se ha agregado exitosamente."}
            )
     
# -------------------------------
# ACTUALIZAR EXPEDIENTE
# -------------------------------
# Para el procesamiento de Propietarios y Profesionales
# se utilizan los módulos:
#
#   - util/propietario.py
#   - util/profesional.py
#
# con el objetivo de centralizar validaciones, parseos y operaciones reutilizables.
@router.put("/expediente/{idExpediente}", response_model=ExpedienteModel)
async def update_expediente(
    request: Request,
    background_tasks: BackgroundTasks,
    idExpediente: int,
    anioMesaEntradaEdit: int = Form(...),
    nroExpedienteMesaEntradaEdit: str = Form(...),
    nroPartidaEdit: str = Form(...),
    sucesionEdit: int = Form(...),
    observacionesEdit: Optional[str] = Form(None),
    idEstadoExpedienteEdit: int = Form(...),
    IDESTADOEXPEDIENTEEditHIDDEN: int = Form(...),
    #catastroRafamHiddenEdit: str = Form(...),
    idTipoPagoEdit: Optional[int] = Form(None),
    cantCuotasEdit: Optional[int] = Form(None),
    fechaPagoPrimerCtaEdit: Optional[date] = Form(None),
    fechaPagoUltimaCtaEdit: Optional[date] = Form(None),
    fechaPagoContadoEdit: Optional[date] = Form(None),
    idInspectorEdit: Optional[int] = Form(None),
    idEstadoInspeccionEdit: Optional[int] = Form(None),
    propietarios: str = Form(...),
    profesionales: str = Form(...),
    boletaPagoPdfEdit: Optional[UploadFile] = File(None),

    propietariosEliminadosEdit: str = Form("[]"),
    profesionalesEliminadosEdit: str = Form("[]"),

    # JSON con los tipos de obra seleccionados
    idTipoObraEdit: str = Form(...),

    session: Session = Depends(get_session)
):
    service = ExpedienteService(session)

    # ------------------------------------
    # OBTENER EXPEDIENTE ACTUAL
    # ------------------------------------
    # Leer el expediente porque debo chequear antes de actualizar si los nros de Expediente y de Permiso estan generados o no
    expediente_actual = service.obtener_expediente_por_id(idExpediente)

    if not expediente_actual:
         return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"error": "Expediente no encontrado."}
    )

    #--------------------------
    # Procesar TIPOS DE OBRA (VIENEN COMO JSON STRING generado a partir de los checkbox)
    #--------------------------
    lista_tiposObras = [int(x) for x in json.loads(idTipoObraEdit)]
    
    if not lista_tiposObras:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"message": "Debe seleccionar al menos un Tipo de Obra"}
        )

    tipos_obras = set(lista_tiposObras)
 
    fechaUltimaMod = datetime.now()

    # --------------------------------------------------
    # ARMAR ARRAYS JSON DE PROPIETARIOS Y PROFESIONALES 
    # --------------------------------------------------
    lista_propietarios = json.loads(propietarios)
    lista_profesionales = json.loads(profesionales)

    lista_propietarios_eliminados = json.loads(propietariosEliminadosEdit)
    lista_profesionales_eliminados = json.loads(profesionalesEliminadosEdit)

    # ------------------------------------
    # ESTADOS DEL EXPEDIENTE
    # ------------------------------------
    idEstadoExpedienteAnterior = IDESTADOEXPEDIENTEEditHIDDEN
    idEstadoExpedienteNuevo = idEstadoExpedienteEdit

    # Validar que no entre a este endpoint por reactivacion. Forzar!
    if (idEstadoExpedienteAnterior == ESTADO_EXPEDIENTE_FINALIZADO and idEstadoExpedienteNuevo != ESTADO_EXPEDIENTE_FINALIZADO):
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "error": "Para reactivar un expediente finalizado debe utilizar la opción de reactivación."
            }
        )
    
    # ------------------------------------------------
    # VALIDAR PDF CORRESPONDIENTE A BOLETA DE PAGO
    # ------------------------------------------------
    #Validar solo si el estado cambia, caso contrario no.   
    if idEstadoExpedienteEdit != idEstadoExpedienteAnterior:
        if idEstadoExpedienteEdit == ESTADO_DER_CONTRUCCION_APAGAR:
            if boletaPagoPdfEdit:
                if boletaPagoPdfEdit.content_type != "application/pdf":
                    return JSONResponse(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        content={"error": "El archivo adjunto debe ser PDF."}
                    )

                contenido_temp = await boletaPagoPdfEdit.read()

                if len(contenido_temp) > 5 * 1024 * 1024:
                    return JSONResponse(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        content={"error": "El PDF supera los 5MB."}
                    )

                await boletaPagoPdfEdit.seek(0)
                adjuntoBoletaPagoPdf = boletaPagoPdfEdit
            else:
                adjuntoBoletaPagoPdf = None
        else:
            adjuntoBoletaPagoPdf = None

    # ------------------------------------
    # VALIDAR PARTIDA CONTRA RAFAM
    # ------------------------------------
    resultado = OracleService.obtener_partida(nroPartidaEdit)

    if not resultado["existe"] :
        catastroRafam = ""
    else:        
        d = resultado["datos"]

        circ = d.get("circuns") or ""
        sec = d.get("seccion") or ""
        mz = d.get("manzana_nro") or ""
        mzlet = d.get("manzana_let") or ""
        par = d.get("parcela_nro") or ""
        parlet = d.get("parcela_let") or ""

        catastroRafam = f"{circ}-{sec}-MZ {mz}{mzlet}-{par}{parlet}"
          
    # -----------------------------------------------
    # GENERAR NROS DE EXPEDIENTE/PERMISO AUTOMATICOS 
    # -----------------------------------------------
    # Generar el nro de Expediente en forma automática por año actual solo cuando es estado seleccionado sea 7 (DERECHO CONTRUCCION PAGO)
            
    # GENERAR NRO EXPEDIENTE SI CORRESPONDE
    nuevo_nroExpediente = expediente_actual.nroExpediente
    anioExpediente = expediente_actual.anioExpediente

    # Leer los estados correspondientes a Expediente a editar 
    if (idEstadoExpedienteEdit == ESTADO_DERECHO_CONSTRUCCION_PAGO and not expediente_actual.nroExpediente):
        anioExpediente = datetime.now().year
        nuevo_nroExpediente = service.obtener_proximo_nro_expediente(anioExpediente)
       
    # GENERAR NRO PERMISO SI CORRESPONDE
    nuevo_nroPermiso = expediente_actual.nroPermiso
    anioPermiso = expediente_actual.anioPermiso

    # Verifica si existe algún tipo de obra 1,3 o 6
    #tiene_tipo_que_genera_permiso = bool(tipos_obras & {1, 3, 6})
    tiene_tipo_que_genera_permiso = bool(tipos_obras & {A_CONSTRUIR,RBC_A_CONSTRUIR,A_DEMOLER})
    
    # Verifica que todavía NO tenga permiso
    no_tiene_permiso = expediente_actual.nroPermiso is None

    # Verifica estado
    estado_correcto = idEstadoExpedienteEdit == ESTADO_DERECHO_CONSTRUCCION_PAGO

    if tiene_tipo_que_genera_permiso and no_tiene_permiso and estado_correcto:
        anioPermiso = datetime.now().year
        nuevo_nroPermiso = service.obtener_proximo_nro_permiso(anioPermiso)

    expediente_actual.nroPermiso = nuevo_nroPermiso
    expediente_actual.anioPermiso = anioPermiso    
            
    # ------------------------------------
    # ARMAR EXPEDIENTE A ACTUALIZAR
    # ------------------------------------
    expediente = ExpedienteModel(
        idExpediente=idExpediente,
        nroExpediente=nuevo_nroExpediente,
        anioExpediente=anioExpediente,
        nroPermiso=nuevo_nroPermiso,
        anioPermiso=anioPermiso,
        catastroRafam = catastroRafam,
        nroEntrada=nroExpedienteMesaEntradaEdit,
        anioMesaEntrada=anioMesaEntradaEdit,
        nroExpedienteMesaEntrada=nroExpedienteMesaEntradaEdit,
        nroPartida=nroPartidaEdit,
        sucesion=sucesionEdit,
        observaciones=observacionesEdit,
        idTipoPago=idTipoPagoEdit,
        fechaPagoContado=fechaPagoContadoEdit,
        cantCuotas=cantCuotasEdit,
        fechaPagoPrimerCta=fechaPagoPrimerCtaEdit,
        fechaPagoUltimaCta=fechaPagoUltimaCtaEdit,
        idInspector=idInspectorEdit,
        idEstadoInspeccion=idEstadoInspeccionEdit,
        idUsuarioModificar=request.session["user_id"],
        fechaUltimaMod=fechaUltimaMod
    )
    
    # ------------------------------------
    # PROCESAR PROPIETARIOS
    # ------------------------------------
    resultado_propietarios = procesar_propietarios(lista_propietarios, request.session["user_id"])

    if "error" in resultado_propietarios:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"message": resultado_propietarios["error"]}
        )

    valoresPropietarios = (resultado_propietarios["valoresPropietarios"])
    emailPropietario = (resultado_propietarios["emailPropietario"])
    celularPropietario = (resultado_propietarios["celularPropietario"])
    
    # ------------------------------------
    # PROCESAR PROFESIONALES
    # ------------------------------------   
    resultado_profesionales = procesar_profesionales(lista_profesionales)

    if "error" in resultado_profesionales:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"message": resultado_profesionales["error"]}
        )

    valoresProfesionales = (resultado_profesionales["valoresProfesionales"])
    emailProfesional = _obtener_emails_profesional_principal(session, resultado_profesionales)
    
    # ------------------------------------
    # ACTUALIZAR EXPEDIENTE
    # ------------------------------------
    from sqlalchemy.inspection import inspect

    for profesional in valoresProfesionales:
        print({
            c.key: getattr(profesional, c.key)
            for c in inspect(profesional).mapper.column_attrs
        })

    exito = service.actualizar_expediente(expediente, tipos_obras, idEstadoExpedienteAnterior, idEstadoExpedienteNuevo, valoresPropietarios, valoresProfesionales, lista_propietarios_eliminados, lista_profesionales_eliminados)

    if exito == "noExiste":
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"error": "Expediente no encontrado."}
        )
    elif exito == "expMesaEntradaExiste":
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={"error": "Para el Nro. y año de Expediente de Mesa de Entrada ya figura un Expediente ingresado. Verifique la información."}
        )

    # ------------------------------------
    # ENVIAR MAIL
    # ------------------------------------
    resultado_mail = ""

    if idEstadoExpedienteAnterior != idEstadoExpedienteNuevo:
        expediente_actualizado = (service.obtener_expediente_por_id(idExpediente))

        resultado_mail = await enviarMailSegunEstado(idEstadoExpedienteNuevo,expediente_actualizado,background_tasks,emailPropietario,celularPropietario,emailProfesional,adjuntoBoletaPagoPdf)

    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={"message": ("El Expediente se ha actualizado exitosamente."),
                 "mail": resultado_mail
        }
    )

# -------------------------------
# REACTIVACION 
# -------------------------------
# Solo para expediente cuyo estado sea Finalizado y ciclo tenga seteado fechaFin
@router.put("/expediente/{idExpediente}/reactivar")
async def reactivar_expediente(
    request: Request,
    background_tasks: BackgroundTasks,
    idExpediente: int,
    idEstadoExpedienteFin: int = Form(...),
    idTipoObraFin: str = Form(...),
    idTipoPagoFin: Optional[int] = Form(None),
    fechaPagoContadoFin: Optional[date] = Form(None),
    cantCuotasFin: Optional[int] = Form(None),
    fechaPagoPrimerCtaFin: Optional[date] = Form(None),
    fechaPagoUltimaCtaFin: Optional[date] = Form(None),
    idInspectorFin: Optional[int] = Form(None),
    idEstadoInspeccionFin: Optional[int] = Form(None),
    observacionesFin: Optional[str] = Form(None),
    propietarios: str = Form(...),
    propietariosEliminadosEdit: str = Form("[]"),
    profesionales: str = Form(...),
    profesionalesEliminadosEdit: str = Form("[]"),
    boletaPagoPdfFin: Optional[UploadFile] = File(None),

    session: Session = Depends(get_session)
):
    service = ExpedienteService(session)

    # ==========================================================
    # BUSCAR EXPEDIENTE
    # ==========================================================
    expediente_actual = service.obtener_expediente_por_id(idExpediente)

    if not expediente_actual:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                "error": "Expediente no encontrado."
            }
        )

    # ==========================================================
    # TIPOS DE OBRA
    # ==========================================================
    try:
        lista_tiposObras = [
            int(x)
            for x in json.loads(idTipoObraFin)
        ]

    except (json.JSONDecodeError, TypeError, ValueError):
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "error": "Los Tipos de Obra enviados no son válidos."
            }
        )

    if not lista_tiposObras:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "error": "Debe seleccionar al menos un Tipo de Obra."
            }
        )

    tipos_obras = set(lista_tiposObras)

    # ------------------------------------------------
    # VALIDAR PDF CORRESPONDIENTE A BOLETA DE PAGO
    # ------------------------------------------------
    if idEstadoExpedienteFin == ESTADO_DER_CONTRUCCION_APAGAR:
        if boletaPagoPdfFin:
            if boletaPagoPdfFin.content_type != "application/pdf":
                return JSONResponse(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    content={"error": "El archivo adjunto debe ser PDF."}
                )

            contenido_temp = await boletaPagoPdfFin.read()

            if len(contenido_temp) > 5 * 1024 * 1024:
                return JSONResponse(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    content={"error": "El PDF supera los 5MB."}
                )

            await boletaPagoPdfFin.seek(0)
            adjuntoBoletaPagoPdf = boletaPagoPdfFin
        else:
                adjuntoBoletaPagoPdf = None
    else:
        adjuntoBoletaPagoPdf = None   

    # ==========================================================
    # PROPIETARIOS / PROFESIONALES
    # ==========================================================
    try:
        lista_propietarios = json.loads(propietarios)
        lista_profesionales = json.loads(profesionales)

        lista_propietarios_eliminados = json.loads(propietariosEliminadosEdit)
        lista_profesionales_eliminados = json.loads(profesionalesEliminadosEdit)

    except (json.JSONDecodeError, TypeError):
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "error": (
                    "Los datos de propietarios o "
                    "profesionales no son válidos."
                )
            }
        )

    # ==========================================================
    # PROCESAR PROPIETARIOS
    # ==========================================================
    resultado_propietarios = procesar_propietarios(
        lista_propietarios,
        request.session["user_id"]
    )

    if "error" in resultado_propietarios:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "message": resultado_propietarios["error"]
            }
        )

    valoresPropietarios = (resultado_propietarios["valoresPropietarios"])

    emailPropietario = (resultado_propietarios["emailPropietario"])

    celularPropietario = (resultado_propietarios["celularPropietario"])

    # ==========================================================
    # PROCESAR PROFESIONALES
    # ==========================================================
    resultado_profesionales = procesar_profesionales(lista_profesionales)

    if "error" in resultado_profesionales:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "message": resultado_profesionales["error"]
            }
        )

    valoresProfesionales = (resultado_profesionales["valoresProfesionales"])
    emailProfesional = _obtener_emails_profesional_principal(session, resultado_profesionales)

    # ==========================================================
    # ARMAR EXPEDIENTE CON LOS DATOS QUE CAMBIAN
    # ==========================================================
    expediente_update = ExpedienteModel(
        idExpediente=idExpediente,
        idTipoPago=idTipoPagoFin,
        fechaPagoContado=fechaPagoContadoFin,
        cantCuotas=cantCuotasFin,
        fechaPagoPrimerCta=fechaPagoPrimerCtaFin,
        fechaPagoUltimaCta=fechaPagoUltimaCtaFin,
        idInspector=idInspectorFin,
        idEstadoInspeccion=idEstadoInspeccionFin,
        observaciones=observacionesFin,
        idUsuarioModificar=request.session["user_id"],
        fechaUltimaMod=datetime.now()
    )

    # ==========================================================
    # REACTIVAR
    # ==========================================================
    exito = service.reactivar_expediente(
        expediente_update=expediente_update,
        idEstadoExpedienteNuevo=idEstadoExpedienteFin,
        tipos_obras=tipos_obras,
        propietarios_data=valoresPropietarios,
        profesionales_data=valoresProfesionales,
        propietarios_eliminados=(lista_propietarios_eliminados),
        profesionales_eliminados=(lista_profesionales_eliminados)
    )

    # ==========================================================
    # RESPUESTAS DE VALIDACIÓN
    # ==========================================================
    if exito == "noExiste":
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                "error": "Expediente no encontrado."
            }
        )

    if exito == "sinCiclo":
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "error": (
                    "El expediente no tiene ciclos registrados."
                )
            }
        )

    if exito == "cicloNoFinalizado":
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "error": (
                    "El último ciclo del expediente "
                    "todavía no está finalizado."
                )
            }
        )

    if exito == "sinTiposObra":
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "error": (
                    "Debe seleccionar al menos un Tipo de Obra."
                )
            }
        )

    # ==========================================================
    # OBTENER EXPEDIENTE ACTUALIZADO
    # ==========================================================
    expediente_reactivado = service.obtener_expediente_por_id(idExpediente)

    # ==========================================================
    # ENVIAR MAIL
    # ==========================================================
    resultado_mail = await enviarMailSegunEstado(
        idEstadoExpedienteFin,
        expediente_reactivado,
        background_tasks,
        emailPropietario,
        celularPropietario,
        emailProfesional,
        adjuntoBoletaPagoPdf
    )

    # ==========================================================
    # RESPUESTA
    # ==========================================================
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "message": (
                "El Expediente se ha reactivado exitosamente."
            ),
            "mail": resultado_mail
        }
    )


# -------------------------------
# ARCHIVAR EXPEDIENTE (ULTIMO CICLO FINALIZADO)
# -------------------------------
@router.post("/expediente/{idExpediente}/archivar")
async def archivar_expediente(
    request: Request,
    idExpediente: int,
    observacionArchivo: Optional[str] = Form(None),
    session: Session = Depends(get_session)
):
    service = ExpedienteService(session)

    resultado = service.archivar_expediente(
        idExpediente=idExpediente,
        idUsuario=request.session["user_id"],
        observacion=observacionArchivo
    )

    if resultado == "noExiste":
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"error": "Expediente no encontrado."}
        )

    if resultado == "sinCiclo":
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"error": "El expediente no tiene ciclos registrados."}
        )

    if resultado == "cicloNoFinalizado":
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"error": "Solo se pueden archivar expedientes cuyo último ciclo esté finalizado."}
        )

    if resultado == "yaArchivado":
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={"error": "El expediente ya se encuentra en archivo."}
        )

    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={"message": "El Expediente ha sido enviado a archivo exitosamente."}
    )


# -------------------------------
# ELIMINAR EXPEDIENTE
# -------------------------------
#EndPoint deshabiltado xq un expediente no se puede eliminar
#Se deja por si en el futuro se pide con alguna salvedad
@router.delete("/expediente/{idExpediente}")
async def delete_expediente(
    idExpediente: int,
    session: Session = Depends(get_session)
):
    service = ExpedienteService(session) 
    exito = service.eliminar_expediente(idExpediente)
   
    if exito == "no existe":
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"error": "Expediente no encontrado"}
        )
    elif exito == "relacionado":
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={"error": "No se puede eliminar el Expediente"}
        )
    else:
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"message": "Expediente eliminado exitosamente"}
        )


# -------------------------------
# REPORTES EXPEDIENTE
# -------------------------------
from math import ceil

PAGE_SIZE = 10 #Corresponde a la paginacion de los reportes

@router.get("/reporte_expedientes")
async def reporte_expedientes(
    request: Request,

    page: int = 1,   #Paginacion de Reporte
    
    nroExpedienteMesaEntrada: Optional[str] = None,
    anio: Optional[str] = None,
    nroPartida: Optional[str] = None,
    propietario: Optional[str] = None,

    idTipoExpediente: Optional[str] = None,
    idEstadoExpediente: Optional[str] = None,
    enArchivo: Optional[str] = None,

    fechaDesde: Optional[str] = None,
    fechaHasta: Optional[str] = None,

    session: Session = Depends(get_session)
):

    idTipoExpediente = int(idTipoExpediente) if idTipoExpediente else None

    idEstadoExpediente = int(idEstadoExpediente) if idEstadoExpediente else None
    enArchivo = enArchivo if enArchivo in ("SI", "NO") else None

    fechaDesde = (
        datetime.strptime(fechaDesde, "%Y-%m-%d").date()
        if fechaDesde else None
    )

    fechaHasta = (
        datetime.strptime(fechaHasta, "%Y-%m-%d").date()
        if fechaHasta else None
    )
    
    service = ExpedienteService(session)

    expedientes = service.buscar_expedientes( nroExpedienteMesaEntrada, anio,nroPartida, propietario, idTipoExpediente, idEstadoExpediente, fechaDesde, fechaHasta, enArchivo)

    tiposExpedientes = (TipoExpedienteService(session).listar_tipoExpedientes())

    estadosExpedientes = (EstadoExpedienteService(session).listar_estados())

    tiposObras = (TipoObraService(session).listar_tipoObras())
    tiposPagos = (TipoPagoService(session).listar_TipoPagos())
    profesionales = (ProfesionalService(session).listar_profesionales())
    inspectores = (InspectorService(session).listar_inspectores())
    estadosInspecciones = (EstadoInspeccionService(session).listar_estados())

    total_registros = len(expedientes)

    total_pages = ceil(total_registros / PAGE_SIZE)

    inicio = (page - 1) * PAGE_SIZE
    fin = inicio + PAGE_SIZE

    expedientes_pagina = expedientes[inicio:fin]

    filtros = {
        "nroExpedienteMesaEntrada": nroExpedienteMesaEntrada,
        "anio": anio,
        "nroPartida": nroPartida if nroPartida else "",
        "propietario": propietario,
        "idTipoExpediente": idTipoExpediente,
        "idEstadoExpediente": idEstadoExpediente,
        "enArchivo": enArchivo,
        "fechaDesde": fechaDesde.strftime("%Y-%m-%d") if fechaDesde else None,
        "fechaHasta": fechaHasta.strftime("%Y-%m-%d") if fechaHasta else None,
    }

    return templates.TemplateResponse(
        "reporte_expedientes.html",
        {
            "request": request,
            "expedientes": expedientes_pagina,
            "page": page,
            "total_pages": total_pages,
            "total_registros": total_registros,
            "filtros": filtros,
            "tiposObras": tiposObras,
            "tiposExpedientes": tiposExpedientes,
            "tiposPagos": tiposPagos,
            "profesionales": profesionales,
            "estadosExpedientes": estadosExpedientes,
            "inspectores": inspectores,
            "estadosInspecciones": estadosInspecciones,
        }
    )

@router.get("/reporte_expedientesProfesional")
async def reporte_expedientesProfesional(
    request: Request,
    page: int = 1,   #Paginacion de Reporte
  
    idProfesional: Optional[str] = None,

    nroExpedienteMesaEntrada: Optional[str] = None,
    anio: Optional[str] = None,
    nroPartida: Optional[str] = None,
    propietario: Optional[str] = None,

    idTipoExpediente: Optional[str] = None,
    idEstadoExpediente: Optional[str] = None,
    enArchivo: Optional[str] = None,

    fechaDesde: Optional[str] = None,
    fechaHasta: Optional[str] = None,

    session: Session = Depends(get_session)
):
    idProfesional = int(idProfesional) if idProfesional else None
    idTipoExpediente = int(idTipoExpediente) if idTipoExpediente else None
    idEstadoExpediente = int(idEstadoExpediente) if idEstadoExpediente else None
    enArchivo = enArchivo if enArchivo in ("SI", "NO") else None

    fechaDesde = (
        datetime.strptime(fechaDesde, "%Y-%m-%d").date()
        if fechaDesde else None
    )

    fechaHasta = (
        datetime.strptime(fechaHasta, "%Y-%m-%d").date()
        if fechaHasta else None
    )
    
    service = ExpedienteService(session)

    expedientes = service.buscar_expedientesProfesional( nroExpedienteMesaEntrada, anio,nroPartida, propietario, idProfesional, idTipoExpediente, idEstadoExpediente, fechaDesde, fechaHasta, enArchivo)

    tiposExpedientes = (TipoExpedienteService(session).listar_tipoExpedientes())

    estadosExpedientes = (EstadoExpedienteService(session).listar_estados())

    profesionales = (ProfesionalService(session).listar_profesionales())

    tiposObras = (TipoObraService(session).listar_tipoObras())
    tiposPagos = (TipoPagoService(session).listar_TipoPagos())
    inspectores = (InspectorService(session).listar_inspectores())
    estadosInspecciones = (EstadoInspeccionService(session).listar_estados())

    total_registros = len(expedientes)

    total_pages = ceil(total_registros / PAGE_SIZE)

    inicio = (page - 1) * PAGE_SIZE
    fin = inicio + PAGE_SIZE

    expedientes_pagina = expedientes[inicio:fin]

    filtros = {
        "nroExpedienteMesaEntrada": nroExpedienteMesaEntrada,
        "anio": anio,
        "nroPartida": nroPartida if nroPartida else "",
        "propietario": propietario,
        "idProfesional": idProfesional,
        "idTipoExpediente": idTipoExpediente,
        "idEstadoExpediente": idEstadoExpediente,
        "enArchivo": enArchivo,
        "fechaDesde": fechaDesde.strftime("%Y-%m-%d") if fechaDesde else None,
        "fechaHasta": fechaHasta.strftime("%Y-%m-%d") if fechaHasta else None,
    }

    return templates.TemplateResponse(
        "reporte_expedientesProfesional.html",
        {
            "request": request,
            "expedientes": expedientes_pagina,
            "page": page,
            "total_pages": total_pages,
            "total_registros": total_registros,
            "filtros": filtros,
            "tiposObras": tiposObras,
            "tiposExpedientes": tiposExpedientes,
            "tiposPagos": tiposPagos,
            "estadosExpedientes": estadosExpedientes,
            "profesionales": profesionales,
            "inspectores": inspectores,
            "estadosInspecciones": estadosInspecciones,
        }
    )

@router.get("/reporte_expedientesArchivo")
async def reporte_expedientesArchivo(
    request: Request,
    page: int = 1,

    nroExpedienteMesaEntrada: Optional[str] = None,
    anio: Optional[str] = None,
    nroPartida: Optional[str] = None,
    propietario: Optional[str] = None,
    idTipoExpediente: Optional[str] = None,
    observacionArchivo: Optional[str] = None,
    fechaArchivoDesde: Optional[str] = None,
    fechaArchivoHasta: Optional[str] = None,

    session: Session = Depends(get_session)
):
    idTipoExpediente = int(idTipoExpediente) if idTipoExpediente else None

    fechaArchivoDesde_dt = (
        datetime.strptime(fechaArchivoDesde, "%Y-%m-%d").date()
        if fechaArchivoDesde else None
    )
    fechaArchivoHasta_dt = (
        datetime.strptime(fechaArchivoHasta, "%Y-%m-%d").date()
        if fechaArchivoHasta else None
    )

    service = ExpedienteService(session)

    expedientes = service.buscar_expedientes_archivados(
        nroExpedienteMesaEntrada=nroExpedienteMesaEntrada,
        anio=anio,
        nro_partida=nroPartida,
        propietario=propietario,
        idTipoExpediente=idTipoExpediente,
        observacionArchivo=observacionArchivo,
        fechaArchivoDesde=fechaArchivoDesde_dt,
        fechaArchivoHasta=fechaArchivoHasta_dt
    )

    tiposExpedientes = TipoExpedienteService(session).listar_tipoExpedientes()
    estadosExpedientes = EstadoExpedienteService(session).listar_estados()
    tiposObras = TipoObraService(session).listar_tipoObras()
    tiposPagos = TipoPagoService(session).listar_TipoPagos()
    profesionales = ProfesionalService(session).listar_profesionales()
    inspectores = InspectorService(session).listar_inspectores()
    estadosInspecciones = EstadoInspeccionService(session).listar_estados()

    total_registros = len(expedientes)
    total_pages = ceil(total_registros / PAGE_SIZE) if total_registros else 1

    if page < 1:
        page = 1
    if page > total_pages:
        page = total_pages

    inicio = (page - 1) * PAGE_SIZE
    fin = inicio + PAGE_SIZE
    expedientes_pagina = expedientes[inicio:fin]

    filtros = {
        "nroExpedienteMesaEntrada": nroExpedienteMesaEntrada or "",
        "anio": anio or "",
        "nroPartida": nroPartida or "",
        "propietario": propietario or "",
        "idTipoExpediente": idTipoExpediente,
        "observacionArchivo": observacionArchivo or "",
        "fechaArchivoDesde": fechaArchivoDesde_dt.strftime("%Y-%m-%d") if fechaArchivoDesde_dt else "",
        "fechaArchivoHasta": fechaArchivoHasta_dt.strftime("%Y-%m-%d") if fechaArchivoHasta_dt else "",
    }

    return templates.TemplateResponse(
        "reporte_expedientesArchivo.html",
        {
            "request": request,
            "expedientes": expedientes_pagina,
            "page": page,
            "total_pages": total_pages,
            "total_registros": total_registros,
            "filtros": filtros,
            "tiposExpedientes": tiposExpedientes,
            "estadosExpedientes": estadosExpedientes,
            "tiposObras": tiposObras,
            "tiposPagos": tiposPagos,
            "profesionales": profesionales,
            "inspectores": inspectores,
            "estadosInspecciones": estadosInspecciones,
        }
    )

@router.get("/reporte_expedientesHistoricos")
async def reporte_expedientesHistoricos(
    request: Request,
    page: int = 1,

    nroExpedienteMesaEntrada: Optional[str] = None,
    anio: Optional[str] = None,
    nroPartida: Optional[str] = None,
    propietario: Optional[str] = None,
    idTipoExpediente: Optional[str] = None,
    idEstadoExpediente: Optional[str] = None,
    enArchivo: Optional[str] = None,

    session: Session = Depends(get_session)
):
    idTipoExpediente = int(idTipoExpediente) if idTipoExpediente else None
    idEstadoExpediente = int(idEstadoExpediente) if idEstadoExpediente else None
    enArchivo = enArchivo if enArchivo in ("SI", "NO") else None

    service = ExpedienteService(session)

    # Primero buscamos todos los históricos con los demás filtros (sin restringir año)
    # para armar las pestañas de años disponibles.
    expedientes_todos = service.buscar_expedientes_historicos(
        nroExpedienteMesaEntrada=nroExpedienteMesaEntrada,
        anio=None,
        nro_partida=nroPartida,
        propietario=propietario,
        idTipoExpediente=idTipoExpediente,
        idEstadoExpediente=idEstadoExpediente,
        enArchivo=enArchivo
    )

    anios = sorted(
        {
            item["expediente"].anioMesaEntrada
            for item in expedientes_todos
            if item["expediente"].anioMesaEntrada is not None
        },
        reverse=True
    )

    hay_otros_filtros = any([
        nroExpedienteMesaEntrada,
        nroPartida,
        propietario,
        idTipoExpediente,
        idEstadoExpediente,
        enArchivo
    ])

    anio_limpio = anio.strip().upper() if anio else ""

    if anio_limpio == "TODOS":
        anio_actual = "TODOS"
        expedientes = expedientes_todos
    elif anio_limpio.isdigit():
        anio_actual = int(anio_limpio)
        expedientes = [
            item for item in expedientes_todos
            if item["expediente"].anioMesaEntrada == anio_actual
            or item["expediente"].anioExpediente == anio_actual
            or item["expediente"].anioPermiso == anio_actual
        ]
    elif hay_otros_filtros:
        # Si filtró por número, partida, propietario, etc. sin elegir año, busca en todos los años
        anio_actual = "TODOS"
        expedientes = expedientes_todos
    elif anios:
        # Por defecto muestra el año más reciente (igual que en /expedientes)
        anio_actual = anios[0]
        expedientes = [
            item for item in expedientes_todos
            if item["expediente"].anioMesaEntrada == anio_actual
        ]
    else:
        anio_actual = None
        expedientes = []

    tiposExpedientes = TipoExpedienteService(session).listar_tipoExpedientes()
    estadosExpedientes = EstadoExpedienteService(session).listar_estados()
    tiposObras = TipoObraService(session).listar_tipoObras()
    tiposPagos = TipoPagoService(session).listar_TipoPagos()
    profesionales = ProfesionalService(session).listar_profesionales()
    inspectores = InspectorService(session).listar_inspectores()
    estadosInspecciones = EstadoInspeccionService(session).listar_estados()

    total_registros = len(expedientes)
    total_pages = ceil(total_registros / PAGE_SIZE) if total_registros else 1

    if page < 1:
        page = 1
    if page > total_pages:
        page = total_pages

    inicio = (page - 1) * PAGE_SIZE
    fin = inicio + PAGE_SIZE
    expedientes_pagina = expedientes[inicio:fin]

    filtros = {
        "nroExpedienteMesaEntrada": nroExpedienteMesaEntrada or "",
        "anio": str(anio_actual) if isinstance(anio_actual, int) else ("TODOS" if anio_limpio == "TODOS" else ""),
        "nroPartida": nroPartida or "",
        "propietario": propietario or "",
        "idTipoExpediente": idTipoExpediente,
        "idEstadoExpediente": idEstadoExpediente,
        "enArchivo": enArchivo or "",
    }

    return templates.TemplateResponse(
        "reporte_expedientesHistoricos.html",
        {
            "request": request,
            "expedientes": expedientes_pagina,
            "page": page,
            "total_pages": total_pages,
            "total_registros": total_registros,
            "anio_actual": anio_actual,
            "anios": anios,
            "filtros": filtros,
            "tiposExpedientes": tiposExpedientes,
            "estadosExpedientes": estadosExpedientes,
            "tiposObras": tiposObras,
            "tiposPagos": tiposPagos,
            "profesionales": profesionales,
            "inspectores": inspectores,
            "estadosInspecciones": estadosInspecciones,
        }
    )

@router.get("/reporte_historial")
async def reporte_historial(
    request: Request
):
    return templates.TemplateResponse(
        "reporte_historial.html",
        {
            "request": request
        }
    )

@router.get("/reporte_historialEstadosExp")
async def reporte_historialEstadosExp(
    request: Request,
    page: int = 1,

    nroExpedienteMesaEntrada: Optional[str] = None,
    anio: Optional[str] = None,
    nroPartida: Optional[str] = None,
    propietario: Optional[str] = None,
    idTipoExpediente: Optional[str] = None,
    enArchivo: Optional[str] = None,

    session: Session = Depends(get_session)
):

    idTipoExpediente = int(idTipoExpediente) if idTipoExpediente else None
    enArchivo = enArchivo if enArchivo in ("SI", "NO") else None
   
    service = ExpedienteService(session)

    tiposExpedientes = (
        TipoExpedienteService(session).listar_tipoExpedientes()
    )

    historialEstados = service.buscar_historialEstadosExpediente(
        nroExpedienteMesaEntrada,
        anio,
        nroPartida,
        propietario,
        idTipoExpediente,
        enArchivo
    )

    filtros = {
        "nroExpedienteMesaEntrada": nroExpedienteMesaEntrada,
        "anio": anio,
        "nroPartida": nroPartida if nroPartida else "",
        "propietario": propietario,
        "idTipoExpediente": idTipoExpediente,
        "enArchivo": enArchivo
    }

    # ---------------------------------------------------------
    # AGRUPAR POR EXPEDIENTE
    # ---------------------------------------------------------
    expedientes = OrderedDict()

    for item in historialEstados:
        id_expediente = item["idExpediente"]

        if id_expediente not in expedientes:

            '''print("=============================================")
            print(
                "EXPEDIENTE:",
                item["nroExpediente"],
                "/",
                item["anio"]
            )
            print("ULTIMO ESTADO:", item["estado"])
            print("FECHA ULTIMO ESTADO:", item["fecha"])
            print("=============================================")
            '''

            expedientes[id_expediente] = {
                "idExpediente": id_expediente,
                "expediente": f"{item['nroExpediente']}",
                "anio": item["anio"],
                "nroLegajo": (
                    f"{item['nroLegajo']}/{item['anio']}"
                    if item["nroLegajo"] and item["anio"]
                    else "—"
                ),
                "nroExpedienteAsignado": (
                    f"{item['nroExpedienteAsignado']}/{item['anioExpediente']}"
                    if item["nroExpedienteAsignado"] and item["anioExpediente"]
                    else "—"
                ),
                "nroPermiso": (
                    f"{item['nroPermiso']}/{item['anioPermiso']}"
                    if item["nroPermiso"] and item["anioPermiso"]
                    else "—"
                ),
                "boolHistorico": item["boolHistorico"],
                "ultEstado": item["estado"],
                "ultEstadoColor": item["colorBadge"],
                "enArchivo": item["enArchivo"],
                "fechaArchivo": item["fechaArchivo"],
                "observacionArchivo": item["observacionArchivo"],
                "historial": []
            }

        expedientes[id_expediente]["historial"].append({
            "estado": item["estado"],
            "fecha": (
                item["fecha"].split(" ")[0]
                if item["fecha"]
                else ""
            ),
            "usuario": item["usuario"]
        })

    expedientes = list(expedientes.values())

    # ---------------------------------------------------------
    # PAGINACION DEL EXPEDIENTE
    # ---------------------------------------------------------
    # Cantidad de expedientes
    total_registros = len(expedientes)

    # Total de páginas
    total_pages = (
        ceil(total_registros / PAGE_SIZE)
        if total_registros
        else 1
    )

    if page < 1:
        page = 1

    if page > total_pages:
        page = total_pages if total_pages > 0 else 1

    # Índices de la página
    inicio = (page - 1) * PAGE_SIZE
    fin = inicio + PAGE_SIZE

    # Expedientes que se mostrarán en la página actual
    expedientes_pagina = expedientes[inicio:fin]

    # ---------------------------------------------------------
    # AGREGAR CICLOS Y ESTADOS A CADA EXPEDIENTE
    # ---------------------------------------------------------
    for expediente in expedientes_pagina:
        historial_ciclos = service.get_historial_expediente(
            expediente["idExpediente"]
        )

        expediente["ciclos"] = historial_ciclos

    # ---------------------------------------------------------
    # DEBUG
    # ---------------------------------------------------------
    '''print("EXPEDIENTES EN PAGINA:", len(expedientes_pagina))

    print("PAGE:", page)
    print("PAGE_SIZE:", PAGE_SIZE)
    print("INICIO:", inicio)
    print("FIN:", fin)
    print("TOTAL EXPEDIENTES:", total_registros)

    for expediente in expedientes_pagina:

        print("---------------------------------------------")
        print(
            "EXPEDIENTE:",
            expediente["expediente"],
            "/",
            expediente["anio"]
        )

        print(
            "CANTIDAD CICLOS:",
            len(expediente["ciclos"])
        )

        for ciclo in expediente["ciclos"]:

            print(
                "  CICLO:",
                ciclo["nroCiclo"],
                "| INICIO:",
                ciclo["fechaInicio"],
                "| FIN:",
                ciclo["fechaFin"]
            )

            print(
                "  ESTADOS:",
                len(ciclo["estados"])
            )

        print("---------------------------------------------")
    '''

    # ---------------------------------------------------------
    # MOSTRAR REPORTE
    # ---------------------------------------------------------
    return templates.TemplateResponse("reporte_historialEstadosExp.html",
        {
            "request": request,
            "expedientes": expedientes_pagina,
            "page": page,
            "total_pages": total_pages,
            "total_registros": total_registros,
            "filtros": filtros,
            "tiposExpedientes": tiposExpedientes
        }
    )
    
# -------------------------------
# ESTADISTICAS EXPEDIENTE
# -------------------------------
@router.get("/reporte_estadistico_estados")
async def reporte_estadistico_estados(
    request: Request,
    fechaDesde: Optional[str] = None,
    fechaHasta: Optional[str] = None,
    session: Session = Depends(get_session)
):

    fechaDesde = (
        datetime.strptime(fechaDesde, "%Y-%m-%d").date()
        if fechaDesde else None
    )

    fechaHasta = (
        datetime.strptime(fechaHasta, "%Y-%m-%d").date()
        if fechaHasta else None
    )

    service = ExpedienteService(session)

    estadisticas = service.obtener_estadisticas_estados(fechaDesde,fechaHasta)

    filtros = {
        "fechaDesde": fechaDesde.strftime("%Y-%m-%d") if fechaDesde else None,
        "fechaHasta": fechaHasta.strftime("%Y-%m-%d") if fechaHasta else None,
    }

    total_movimientos = sum(item.cantidad for item in estadisticas)

    estado_mayor_item = (
        max(
            estadisticas,
            key=lambda x: x.cantidad
        )
        if estadisticas
        else None
    )

    estado_mayor = (
        estado_mayor_item.estado
        if estado_mayor_item
        else "Sin datos"
    )

    color_estado_mayor = (
        estado_mayor_item.colorBadge
        if estado_mayor_item
        else "secondary"
    )

    expedientes_finalizados = next(
        (
            item.cantidad
            for item in estadisticas
            if item.estado == "EXPEDIENTE FINALIZADO"
        ),
        0
    )

    estados = [item.estado for item in estadisticas]
    cantidades = [item.cantidad for item in estadisticas]
    colores = [
                {
                    "danger": "#dc3545",
                    "primary": "#007bff",
                    "warning": "#ffc107",
                    "info": "#17a2b8",
                    "secondary": "#6c757d",
                    "success": "#28a745",
                    "dark": "#343a40"
                }.get(item.colorBadge, "#6c757d")
                for item in estadisticas
                ]

    return templates.TemplateResponse(
        "estadistica_expedientesEstados.html",
        {
            "request": request,
            "estadisticas": estadisticas,
            "filtros": filtros,
            "total_movimientos": total_movimientos,
            "estado_mayor": estado_mayor,
            "color_estado_mayor": color_estado_mayor,
            "expedientes_finalizados": expedientes_finalizados,
            "estados": estados,
            "cantidades": cantidades,
            "colores": colores
        }
    )