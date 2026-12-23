import asyncio
import html as html_lib
import logging
import os
import re
import smtplib
from datetime import datetime
from email.header import Header
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formataddr, formatdate, make_msgid
from typing import List, Optional, Union

from dotenv import load_dotenv
from fastapi import UploadFile

# Servicio para el envio de los distintos mails segun los estados seleccionados por el usuario
# Cada estado tiene un formato distinto y algunos tienen adjuntos

# ---------------------------------
# LOGGER
# ---------------------------------
logger = logging.getLogger(__name__)


def _cargar_config_smtp():
    """Recarga las variables SMTP desde .env para reflejar cambios sin reiniciar uvicorn."""
    load_dotenv(override=True)
    smtp_server = (os.getenv("MAIL_SERVER") or "").strip()
    smtp_port = int(os.getenv("MAIL_PORT", 25))
    mail_user = (os.getenv("MAIL_USERNAME") or "").strip()
    mail_pass = os.getenv("MAIL_PASSWORD") or ""
    mail_tls = str(os.getenv("MAIL_TLS", "False")).strip().lower() in ("true", "1", "yes")
    mail_ssl = str(os.getenv("MAIL_SSL", "False")).strip().lower() in ("true", "1", "yes")
    remitente = (os.getenv("MAIL_FROM") or mail_user or "obrasparticulares@9dejulio.gov.ar").strip()
    copia_env = (os.getenv("MAIL_CC") or "").strip()
    return smtp_server, smtp_port, mail_user, mail_pass, mail_tls, mail_ssl, remitente, copia_env


def _html_a_texto_plano(cuerpo_html: str) -> str:
    """Genera una versión de texto plano legible a partir del HTML para evitar penalizaciones anti-spam."""
    texto = re.sub(r"(?i)<\s*br\s*/?\s*>", "\n", cuerpo_html)
    texto = re.sub(r"(?i)</\s*(p|div|h[1-6]|li|hr)\s*>", "\n", texto)
    texto = re.sub(r"(?i)<\s*li[^>]*>", "- ", texto)
    texto = re.sub(r"<[^>]+>", "", texto)
    texto = html_lib.unescape(texto)
    lineas = [linea.strip() for linea in texto.splitlines()]
    return "\n".join(linea for linea in lineas if linea)


def _normalizar_lista_emails(valor: Optional[Union[str, List[str], tuple]]) -> List[str]:
    if not valor:
        return []
    elementos = [valor] if isinstance(valor, str) else list(valor)
    resultado = []
    for item in elementos:
        if not item:
            continue
        for parte in str(item).replace(";", ",").split(","):
            email = parte.strip()
            if email and "@" in email:
                resultado.append(email)
    return resultado


def _enviar_smtp_sync(
    destinatario: Union[str, List[str]],
    asunto: str,
    cuerpo_html: str,
    cc: Optional[Union[str, List[str]]] = None,
    adjunto_bytes: Optional[bytes] = None,
    adjunto_nombre: Optional[str] = None,
):
    destinatarios_to = []
    vistos = set()
    for email_to in _normalizar_lista_emails(destinatario):
        if email_to.lower() not in vistos:
            destinatarios_to.append(email_to)
            vistos.add(email_to.lower())

    if not destinatarios_to:
        raise ValueError(f"Destinatario inválido: {destinatario}")

    smtp_server, smtp_port, mail_user, mail_pass, mail_tls, mail_ssl, remitente, copia_env = _cargar_config_smtp()
    if not smtp_server:
        raise RuntimeError("MAIL_SERVER no está configurado en .env")

    # Armar lista de copias (CC del expediente + MAIL_CC opcional del .env) sin duplicados ni repetir TO
    copias = []
    for email_cc in (_normalizar_lista_emails(cc) + _normalizar_lista_emails(copia_env)):
        if email_cc.lower() not in vistos:
            copias.append(email_cc)
            vistos.add(email_cc.lower())

    cuerpo_plano = _html_a_texto_plano(cuerpo_html)
    parte_alternativa = MIMEMultipart("alternative")
    parte_alternativa.attach(MIMEText(cuerpo_plano, "plain", "utf-8"))
    parte_alternativa.attach(MIMEText(cuerpo_html, "html", "utf-8"))

    if adjunto_bytes is not None:
        msg = MIMEMultipart("mixed")
        msg.attach(parte_alternativa)
        nombre_archivo = adjunto_nombre or "boleta_pago.pdf"
        adjunto = MIMEApplication(adjunto_bytes, _subtype="pdf")
        adjunto.add_header("Content-Disposition", "attachment", filename=nombre_archivo)
        msg.attach(adjunto)
    else:
        msg = parte_alternativa

    msg["From"] = formataddr((str(Header("Obras Particulares 9 de Julio", "utf-8")), remitente))
    msg["To"] = ", ".join(destinatarios_to)
    if copias:
        msg["Cc"] = ", ".join(copias)
    msg["Subject"] = str(Header(asunto, "utf-8"))
    msg["Date"] = formatdate(localtime=True)
    dominio_remitente = remitente.split("@")[-1] if "@" in remitente else "9dejulio.gov.ar"
    msg["Message-ID"] = make_msgid(domain=dominio_remitente)

    smtp_cls = smtplib.SMTP_SSL if mail_ssl else smtplib.SMTP
    with smtp_cls(smtp_server, smtp_port, timeout=15) as server:
        if mail_tls and not mail_ssl:
            server.ehlo()
            server.starttls()
            server.ehlo()
        if mail_user and mail_pass:
            server.login(mail_user, mail_pass)
        rechazados = server.send_message(msg)

    if rechazados:
        raise RuntimeError(f"Destinatarios rechazados por SMTP ({smtp_server}:{smtp_port}): {rechazados}")

    to_info = ", ".join(destinatarios_to)
    cc_info = ", ".join(copias) if copias else "None"
    logger.info(f"Email enviado a {to_info} CC: {cc_info} ({smtp_server}:{smtp_port})")


async def _enviar_correo_base(
    destinatario: Union[str, List[str]],
    asunto: str,
    cuerpo_html: str,
    cc: Optional[Union[str, List[str]]] = None,
    archivo: Optional[UploadFile] = None,
):
    adjunto_bytes = None
    adjunto_nombre = None

    if archivo is not None:
        await archivo.seek(0)
        adjunto_bytes = await archivo.read()
        await archivo.seek(0)
        adjunto_nombre = archivo.filename or "boleta_pago.pdf"

    try:
        await asyncio.to_thread(
            _enviar_smtp_sync,
            destinatario,
            asunto,
            cuerpo_html,
            cc,
            adjunto_bytes,
            adjunto_nombre,
        )
    except Exception as e:
        logger.error(f"Error enviando email a {destinatario} (CC: {cc}): {e}")
        raise


encabezadoMail = """
<h3>
MUNICIPALIDAD DE 9 DE JULIO - SEC. DE VIVIENDA Y URBANISMO <br>
OFICINA DE OBRAS PARTICULARES <br>
EXPEDIENTE DE OBRA
</h3>
<hr>
"""

footerMail = """
<hr>
<p>
Líneas Rotativas: 2317 - 610000<br>
Interno: 133 - Oficina de Obras Particulares
</p>
"""


async def enviar_mail_aInspeccionar(destinatario: str, data: dict, cc: str = None, archivo: UploadFile = None):
    nro = data["nroExpedienteMesaEntrada"]
    anio = data["anioMesaEntrada"]
    celularPropietario = data["celularPropietario"]

    subject = f"AVISO A INSPECCION EXPTEDIENTE Mesa de Entradas N° {nro}/{anio}"

    body = f"""
    {encabezadoMail}

    <p>
    Buen día,<br><br>

    nos ponemos en contacto para informarle que la Carpeta de Obra del <b> Expediente Mesa de Entrada: {nro}/{anio}</b> ha pasado a <b> INSPECCION </b>.<br>
    Para la coordinación de la misma, de ser necesario, nos pondremos en contacto al telefono: {celularPropietario} brindado por usted en la nota al intendente.
    </p>
    
    <br>

    <p>Saludos cordiales.</p>

    {footerMail}
    """

    await _enviar_correo_base(destinatario, subject, body, cc=cc)


async def enviar_mail_aUrbanismo(destinatario: str, data: dict, cc: str = None, archivo: UploadFile = None):
    nro = data["nroExpedienteMesaEntrada"]
    anio = data["anioMesaEntrada"]

    subject = f"AVISO DE PASE A URBANISMO DE EXPTEDIENTE Mesa de Entradas N° {nro}/{anio}"

    body = f"""
    {encabezadoMail}

    <p>
    Buen día,<br><br>

    nos ponemos en contacto para informarle que la Carpeta de Obra del <b> Expediente Mesa de Entrada: {nro}/{anio}</b> ha sido INSPECCIONADA y pasó a la Oficina de Urbanismo para su <b> Revisión.</b><br>
    </p>
    
    <br>

    <p>Saludos cordiales.</p>

    {footerMail}
    """

    await _enviar_correo_base(destinatario, subject, body, cc=cc)


async def enviar_mail_carpetaIncompleta(destinatario: str, data: dict, cc: str = None, archivo: UploadFile = None):
    nro = data["nroExpedienteMesaEntrada"]
    anio = data["anioMesaEntrada"]

    subject = f"AVISO DE CARPETA INCOMPLETA EXPTEDIENTE Mesa de Entradas N° {nro}/{anio}"

    body = f"""
    {encabezadoMail}

    <p>
    Buen día,<br><br>

    nos ponemos en contacto para informarle que la Carpeta de Obra del <b> Expediente Mesa de Entrada: {nro}/{anio}</b> ha sido ingresada <b>INCOMPLETA</b>.
    </p>

    <p>Faltan algunos de los siguientes datos:</p>

    <ul>
        <li>Carpeta Amarilla Incompleta</li>
        <li>Nota de la Intendente Incompleta</li>
        <li>Falta Planilla de Estadísticas</li>
    </ul>

    <p>
    Se solicita que se acerque a la oficina para completar la información.<br>
    Mientras tanto, el expediente queda retenido en esta oficina.
    </p>

    <br>

    <p>Saludos cordiales.</p>

    {footerMail}
    """

    await _enviar_correo_base(destinatario, subject, body, cc=cc)


async def enviar_mail_derechoConstruccionAPagar(destinatario: str, data: dict, cc: str = None, archivo: UploadFile = None):
    # Este mail envia un archivo adjunto formato pdf
    nro = data["nroExpedienteMesaEntrada"]
    anio = data["anioMesaEntrada"]
    anio_actual = datetime.now().year

    subject = f"NOTIFICACION DE DERECHO DE CONSTRUCCION EXPTEDIENTE Mesa de Entradas N° {nro}/{anio}"

    body = f"""
    {encabezadoMail}

    <p>
    Buen día,<br><br>

    nos ponemos en contacto para enviarle en ADJUNTO archivo pdf con la LIQUIDACIÓN DE LOS DERECHOS DE CONSTRUCCION (Ordenanza Fiscal e Impositiva {anio_actual}) perteneciente al <b> Expediente Mesa de Entrada: {nro}/{anio}</b>, para que pueda efectura el pago de los mismos. 
    Información con fecha de vencimiento.<br>
    <b>Por favor confirmar recepción</b>.
    </p>

    <p>Se solicita que una vez efectuado el pago de los mismos se acerque a esta Oficina con una copia del pago para incorporarla al Expediente</p>

    <br>

    <p>Saludos cordiales.</p>

    {footerMail}
    """

    await _enviar_correo_base(destinatario, subject, body, cc=cc, archivo=archivo)


async def enviar_mail_expedienteConDeuda(destinatario: str, data: dict, cc: str = None, archivo: UploadFile = None):
    nro = data["nroExpedienteMesaEntrada"]
    anio = data["anioMesaEntrada"]

    subject = f"AVISO DE DEUDA EXPTEDIENTE Mesa de Entradas N° {nro}/{anio}"

    body = f"""
    {encabezadoMail}

    <p>
    Buen día,<br><br>

    nos ponemos en contacto para informarle que el <b> Expediente Mesa de Entrada: {nro}/{anio}</b> posee <b>deudas municipales</b>.
    </p>

    <p>Solicitamos se acerque a la <b> OFICINA DE INGRESOS PUBLICOS </b> a regularizar el estado de la deuda. Esto implica:</p>

    <ul>
        <li>Pedir la Solicitud del Informe de Deuda</li>
        <li>Cancelar dicha deuda (Presentación de pagos)</li>
    </ul>

    <p>
    Una vez realizado lo anterior en la Oficina de Ingresos Públicos esta oficna (Obras Particulares) le expedirá el CERTIFICADO LIBRE DE DEUDA. Una vez expedido el certificado se podra proseguir con el trámite iniciado.
    
    <br>
    Queda usted debidamente notificado.
    </p>

    <br>

    <p>Saludos cordiales.</p>

    {footerMail}
    """

    await _enviar_correo_base(destinatario, subject, body, cc=cc)


async def enviar_mail_expedienteFinalizado(destinatario: str, data: dict, cc: str = None, archivo: UploadFile = None):
    nro = data["nroExpedienteMesaEntrada"]
    anio = data["anioMesaEntrada"]

    subject = f"AVISO DE FINALIZACIÓN DE TRÁMITE EXPTEDIENTE Mesa de Entradas N° {nro}/{anio}"

    body = f"""
    {encabezadoMail}

    <p>
    Buen día,<br><br>

    nos ponemos en contacto desde la Oficina de Obras Particulares para informarle que el trámite correspondiente al <b> Expediente Mesa de Entrada: {nro}/{anio}</b> ha <b>FINALIZADO</b>.
    </p>
    <p><b>Se solicita que se acerque a esta oficina para Retirar los Planos.</b><br></p>

    <br>

    <p>Saludos cordiales.</p>

    {footerMail}
    """

    await _enviar_correo_base(destinatario, subject, body, cc=cc)


async def enviar_mail_expedienteACatastro(destinatario: str, data: dict, cc: str = None, archivo: UploadFile = None):
    nro = data["nroExpedienteMesaEntrada"]
    anio = data["anioMesaEntrada"]
    partida = data["nroPartida"]

    subject = f"AVISO DE PASE A CATASTRO EXPTEDIENTE Mesa de Entradas N° {nro}/{anio}"

    body = f"""
    {encabezadoMail}

    <p>
    Buen día,<br><br>

    nos ponemos en contacto para informarle que la Carpeta de Obra del <b> Expediente Mesa de Entrada: {nro}/{anio}</b> ha sido enviada a la <b>Oficna de Catastro</b> para la revisión de los datos catastrales, Nº de Partida {partida} y titularidad de la propiedad.
    </p>
    <br>
    <p>De corresponder desde la oficina de Catastro se comunicarán para corregir y/o agregar información faltante. Caso contrario el expediente continua con su recorrido</p>

    <br>

    <p>Saludos cordiales.</p>

    {footerMail}
    """

    await _enviar_correo_base(destinatario, subject, body, cc=cc)
