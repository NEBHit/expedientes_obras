import logging
import asyncio

from fastapi import BackgroundTasks, UploadFile

from email_validator import validate_email, EmailNotValidError

from models.expediente_model import ExpedienteModel

from services.email_service import (
    enviar_mail_carpetaIncompleta,
    enviar_mail_expedienteACatastro,
    enviar_mail_expedienteConDeuda,
    enviar_mail_aInspeccionar,
    enviar_mail_aUrbanismo,
    enviar_mail_derechoConstruccionAPagar,
    enviar_mail_expedienteFinalizado,
)

logger = logging.getLogger(__name__)

# -------------------------
# VALIDACIÓN EMAIL
# -------------------------
def _normalizar_email(email: str) -> str | None:
    if not email:
        return None
    limpio = str(email).strip()
    if not limpio or limpio.lower() in ("none", "null", "undefined"):
        return None
    return limpio


def es_email_valido(email: str) -> bool:
    limpio = _normalizar_email(email)
    if not limpio:
        return False
    try:
        validate_email(limpio, check_deliverability=True)
        return True
    except EmailNotValidError as e:
        logger.warning(f"Email inválido: {limpio} - {e}")
        return False


def _evaluar_email(email: str) -> tuple[str | None, str]:
    """Devuelve (email_limpio_si_valido, estado) donde estado es 'ok', 'vacio' o 'invalido'."""
    limpio = _normalizar_email(email)
    if not limpio:
        return None, "vacio"
    if es_email_valido(limpio):
        return limpio, "ok"
    return None, "invalido"


def obtener_destinatarios(idEstadoExpediente: int, mailProp: str, mailProf:str):
    funcion = MAPA_DESTINATARIOS.get(idEstadoExpediente)

    if not funcion:
        return {"to": None, "cc": None}

    data = funcion(mailProp,mailProf)

    # Limpiar nulos
    to = data.get("to")
    cc = data.get("cc") # Si el dia de mañana hay que enviarlo a mas de un destinatario con CC reemplazar por esto: [email for email in data.get("cc", []) if email]

    return {
        "to": to,
        "cc": cc
    }

def destinatario_propietario_con_profesional(mailProp: str, mailProf:str):
    return {
        "to": mailProp,
        "cc": mailProf
    }

def destinatario_profesional_con_propietario(mailProp: str, mailProf:str):
    return {
        "to": mailProf,
        "cc": mailProp
    }

ESTADOS_PROFESIONAL_PRINCIPAL = {1, 2, 4, 5}
ESTADOS_PROPIETARIO_PRINCIPAL = {3, 6, 8}

# -------------------------
# MAPA DE DESTINATARIOS
# -------------------------
#Este mapa se arma relacionando el estado del expediente
MAPA_DESTINATARIOS = {
    1: destinatario_profesional_con_propietario,
    2: destinatario_profesional_con_propietario,
    3: destinatario_propietario_con_profesional,
    4: destinatario_profesional_con_propietario,
    5: destinatario_profesional_con_propietario,
    6: destinatario_propietario_con_profesional,
    8: destinatario_propietario_con_profesional
}

# -------------------------
# MAPA DE MAILS
# -------------------------
MAPA_MAILS = {
    1: enviar_mail_carpetaIncompleta,
    2: enviar_mail_expedienteACatastro,
    3: enviar_mail_expedienteConDeuda,
    4: enviar_mail_aInspeccionar,
    5: enviar_mail_aUrbanismo,
    6: enviar_mail_derechoConstruccionAPagar,
    8: enviar_mail_expedienteFinalizado,
}

# -------------------------
# WRAPPER ASYNC
# -------------------------
def ejecutar_async(func, *args):
    asyncio.run(func(*args))


# -------------------------
# FUNCIÓN PRINCIPAL
# -------------------------
async def enviarMailSegunEstado(idEstadoExpediente: int, expediente: ExpedienteModel, background_tasks: BackgroundTasks, emailPropietario: str, celularPropietario: str, emailProfesional: str, archivo: UploadFile = None ):
    try:
        idEstadoExpediente = int(idEstadoExpediente)

        funcion_mail = MAPA_MAILS.get(idEstadoExpediente)

        if not funcion_mail:
            return {
                "ok": False,
                "mensaje": ""
            }

        # SOLO DATOS NECESARIOS
        data_mail = {
            "nroExpedienteMesaEntrada": expediente.nroExpedienteMesaEntrada,
            "anioMesaEntrada": expediente.anioMesaEntrada,
            "celularPropietario": celularPropietario,
            "nroPartida": expediente.nroPartida,
        }

        mail_prop_valido, estado_prop = _evaluar_email(emailPropietario)
        mail_prof_valido, estado_prof = _evaluar_email(emailProfesional)

        to = None
        cc = None
        mensaje_resultado = "El email fue enviado correctamente."

        if idEstadoExpediente in ESTADOS_PROFESIONAL_PRINCIPAL:
            # Estados 1, 2, 4, 5: Profesional es TO y Propietario es CC
            if mail_prof_valido:
                to = mail_prof_valido
                if mail_prop_valido:
                    cc = mail_prop_valido
                else:
                    motivo_prop = (
                        "no tiene correo cargado"
                        if estado_prop == "vacio"
                        else "tiene un correo inválido"
                    )
                    mensaje_resultado = (
                        f"El email se envió al profesional. Aviso: el propietario principal {motivo_prop} (no se envió copia)."
                    )
            elif mail_prop_valido:
                # Opción A: si el profesional no tiene correo válido, enviar igualmente al propietario
                to = mail_prop_valido
                cc = None
                if estado_prof == "vacio":
                    mensaje_resultado = (
                        "El profesional principal no tiene correo cargado; el email se envió únicamente al propietario."
                    )
                else:
                    mensaje_resultado = (
                        "El correo del profesional principal es inválido; el email se envió únicamente al propietario."
                    )
            else:
                return {
                    "ok": False,
                    "mensaje": "No se pudo enviar el email: ni el profesional principal ni el propietario principal tienen un correo válido cargado."
                }
        elif idEstadoExpediente in ESTADOS_PROPIETARIO_PRINCIPAL:
            # Estados 3, 6, 8: Propietario es TO y Profesional es CC
            if not mail_prop_valido:
                motivo_prop = (
                    "no tiene correo cargado"
                    if estado_prop == "vacio"
                    else "tiene un correo inválido"
                )
                return {
                    "ok": False,
                    "mensaje": f"No se pudo enviar el email: el propietario principal {motivo_prop}."
                }

            to = mail_prop_valido
            if mail_prof_valido:
                cc = mail_prof_valido
            elif estado_prof == "vacio":
                mensaje_resultado = (
                    "El email se envió al propietario. Aviso: el profesional principal no tiene correo cargado (no se envió copia)."
                )
            else:
                mensaje_resultado = (
                    "El email se envió al propietario. Aviso: el correo del profesional principal es inválido (no se envió copia)."
                )
        else:
            return {
                "ok": False,
                "mensaje": ""
            }

        logger.info(f"Enviando mail TO: {to} CC: {cc}")

        await funcion_mail(to, data_mail, cc, archivo)

        logger.info("MAIL ENVIADO OK")

        return {
            "ok": True,
            "mensaje": mensaje_resultado
        }

    except Exception as e:
        logger.error(f"Error al enviar email: {str(e)}")

        return {
            "ok": False,
            "mensaje": f"Error al enviar email: {str(e)}"
        }
        
       