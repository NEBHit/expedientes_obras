
# ------------------------------------------------------------
# Procesamiento y validación de profesionales del expediente
# ------------------------------------------------------------
# Este módulo:
#
# - Convierte y normaliza datos recibidos desde el formulario
# - Parsea la cadena de profesionales enviada desde frontend
# - Genera objetos Expediente_ProfesionalModel
# - Valida que no existan profesionales duplicados de lso enviados en el frontend
# - Verifica que exista al menos un profesional cargado en el frontend
# - Controla que haya un único Contacto Principal en el frontend
# - Obtiene el email del profesional principal
#
# Formato esperado:
#     idProfesional/contactoPpal/email
#
# Ejemplo:
#     15/1/test@mail.com
#
# Retorna:
# - Datos procesados listos para guardar por el backend
# - Profesional principal
# - Email principal
# - Mensajes de error de validación en caso necesario
# ------------------------------------------------------------

from models.expediente_profesional_model import Expediente_ProfesionalModel

def to_int(valor, default=None):
    try:
        if valor in (None, "", "0", "null", "undefined"):
            return default

        return int(valor)

    except (ValueError, TypeError):
        return default

def obtener_clave_profesional(parsed: dict):
    return (parsed.get("idProfesional")
        #parsed.get("rolProfesional")
    )

def parse_profesional_string(valor: str):
    partes = valor.split("/")

    if len(partes) < 2:
        return None

    return {
        "idProfesional": to_int(partes[0]),
        "contactoPpal": to_int(partes[1], 0),
        "email": partes[2] if len(partes) > 2 else None
    }

def procesar_profesionales(lista_profesionales):
    valoresProfesionales = []

    emailProfesional = None
    profesional_principal = None

    profesionales_vistos = set()

    for valor in lista_profesionales:
        parsed = parse_profesional_string(valor)

        if not parsed:
            continue

        # ------------------------------------
        # VALIDAR DUPLICADOS EN EL FORM
        # ------------------------------------
        clave = obtener_clave_profesional(parsed)

        if clave in profesionales_vistos:
           return {"error": "Hay profesionales duplicados en la carga"}
        
        profesionales_vistos.add(clave)

        # ------------------------------------
        # AGREGAR
        # ------------------------------------
        valoresProfesionales.append(Expediente_ProfesionalModel(**parsed))

        # ------------------------------------
        # PROFESIONAL PRINCIPAL
        # ------------------------------------
        if (parsed.get("contactoPpal") == 1 and not profesional_principal):
            profesional_principal = parsed
            emailProfesional = parsed.get("email")

    # ------------------------------------
    # VALIDACIONES
    # ------------------------------------
    if not valoresProfesionales:
        return {"error": "Debe ingresar al menos un profesional"}
       
    if not profesional_principal:
       return {"error": "Debe marcar al menos un Profesional como Contacto Ppal"}
      
    return {
        "valoresProfesionales": valoresProfesionales,
        "profesional_principal": profesional_principal,
        "emailProfesional": emailProfesional
    }