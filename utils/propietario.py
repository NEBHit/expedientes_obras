# ------------------------------------------------------------
# Procesamiento y validación de propietarios del expediente
# ------------------------------------------------------------
# Este módulo:
#
# - Convierte y normaliza datos recibidos desde el formulario
# - Parsea la cadena de propietarios enviada desde frontend
# - Genera objetos PropietarioModel
# - Valida que no existan propietarios duplicados en los enviados desde el frontend
# - Controla inconsistencias entre CUIL/CUIT y apellido
# - Verifica que exista al menos un propietario cargado en los enviados desde el frontend
# - Obtiene el propietario principal del expediente
# - Recupera email y celular del contacto principal
#
# Validaciones implementadas:
#
# 1) Propietarios repetidos
#    No permite cargar dos veces el mismo propietario
#    comparando:
#       - CUIL/CUIT
#       - Apellido
#       - Nombre
#
# 2) Inconsistencia CUIL/APELLIDO
#    Un mismo CUIL/CUIT no puede estar asociado
#    a distintos apellidos.
#
# 3) Contacto principal
#    Debe existir al menos un propietario marcado
#    como Figura/Contacto Principal.
#
# Formato esperado:
#
# cuil/apellido/nombre/figuraPpal/calle/nro/piso/dpto/
# areaCelular/nroCelular/email
#
# Ejemplo:
#
# 20-12345678-9/Perez/Juan/1/San Martin/123//A/2317/15445566/test@mail.com
#
# Retorna:
#
# - Lista de propietarios procesados
# - Propietario principal
# - Email del propietario principal
# - Celular del propietario principal
# - Mensajes de error de validación
# ------------------------------------------------------------

import re
from models.propietario_model import PropietarioModel

REGEX_EMAIL = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]{2,}$")

def normalizar_texto(valor):
    return (valor or "").strip().lower()

def obtener_clave_propietario(parsed: dict):
    propietario = parsed["propietario"]

    return (
        normalizar_texto(propietario.cuil_cuit),
        normalizar_texto(propietario.apellido),
        normalizar_texto(propietario.nombre),
    )

def validar_propietarios_repetidos(valores_propietarios: list):
    propietarios_vistos = set()

    for parsed in valores_propietarios:
        clave = obtener_clave_propietario(parsed)

        if clave in propietarios_vistos:
            propietario = parsed["propietario"]

            return {"error": (
                        f"El propietario "
                        f"{propietario.apellido}, {propietario.nombre} "
                        f"({propietario.cuil_cuit}) "
                        f"se encuentra repetido."
                    )
            }
        propietarios_vistos.add(clave)
    return None

def validar_cuil_apellido(valores_propietarios: list):
    cuits_map = {}

    for p_dict in valores_propietarios:
        propietario = p_dict["propietario"]

        cuil = normalizar_texto(propietario.cuil_cuit)
        apellido = normalizar_texto(propietario.apellido)

        if cuil in cuits_map:
            if cuits_map[cuil] != apellido:
                return {
                    "error": (
                        f"El Cuil/Cuit {propietario.cuil_cuit} "
                        f"fue ingresado con distintos apellidos."
                    )
                }

        else:
            cuits_map[cuil] = apellido

    return None

def validar_emails_propietarios(valores_propietarios: list):
    for p_dict in valores_propietarios:
        propietario = p_dict["propietario"]
        email = (propietario.email or "").strip().lower()
        propietario.email = email

        if not email or not REGEX_EMAIL.match(email):
            return {
                "error": (
                    f"El email del propietario {propietario.apellido}, {propietario.nombre} "
                    f"no tiene un formato válido (ej: nombre@gmail.com)."
                )
            }

    return None

def obtener_propietario_principal(valores_propietarios: list):
    for p_dict in valores_propietarios:
        if p_dict.get("figuraPpal", "") == 1:
            propietario = p_dict["propietario"]

            return {
                "propietario": propietario,
                "email": propietario.email,
                "celular": (
                    f"{propietario.areaCelular}-"
                    f"{propietario.nroCelular}"
                )
            }

    return None

#-------------------------------------------------
#Funciones de ayuda para parsear datos
#-------------------------------------------------
CAMPOS_PROPIETARIO = [
    "cuil_cuit",
    "apellido",
    "nombre",
    "figuraPpal",
    "calle",
    "nroCalle",
    "piso",
    "nroDpto",
    "areaCelular",
    "nroCelular",
    "email"
]

def to_int(valor, default=None):
    if valor in (None, "", "null", "undefined"):
        return default
    return int(valor)

def parse_propietario_string(valor: str, user_id: int):
    """
    Convierte:
    'cuil/apellido/nombre/...'
    en:
    { propietario: PropietarioModel, figuraPpal:int }
    """
    partes = valor.split("/")

    if len(partes) < len(CAMPOS_PROPIETARIO): return None

    data = dict(zip(CAMPOS_PROPIETARIO, partes))

    propietario = PropietarioModel(
        cuil_cuit=data["cuil_cuit"],
        apellido=data["apellido"],
        nombre=data["nombre"],
        calle=data["calle"],
        nroCalle=to_int(data["nroCalle"]),
        piso=data["piso"],
        nroDpto=data["nroDpto"],
        areaCelular=to_int(data["areaCelular"]),
        nroCelular=to_int(data["nroCelular"]),
        email=(data["email"] or "").strip().lower(),
        idUsuarioCrear=user_id
    )

    return {
        "propietario": propietario,
        "figuraPpal": to_int(data["figuraPpal"], 0)
    }

def procesar_propietarios(lista_propietarios: list,user_id):
    valores_propietarios = []

    for valor in lista_propietarios:
        if not valor: continue

        parsed = parse_propietario_string(valor, user_id)

        if parsed: valores_propietarios.append(parsed)

    # VALIDAR EXISTENCIA
    if not valores_propietarios:
        return {"error": "Debe ingresar al menos un propietario"}

    # VALIDAR REPETIDOS
    resultado_repetidos = validar_propietarios_repetidos(valores_propietarios)

    if resultado_repetidos:
        return resultado_repetidos

    # VALIDAR CUIL/APELLIDO
    resultado_cuil = validar_cuil_apellido(valores_propietarios)

    if resultado_cuil:
        return resultado_cuil

    # VALIDAR FORMATO DE EMAIL DE PROPIETARIOS
    resultado_email = validar_emails_propietarios(valores_propietarios)

    if resultado_email:
        return resultado_email

    # OBTENER PROPIETARIO PRINCIPAL
    propietario_principal = obtener_propietario_principal(valores_propietarios)

    if not propietario_principal:
        return {"error": ("Debe marcar al menos un Propietario como Contacto Ppal")}

    return {
        "valoresPropietarios": valores_propietarios,
        "propietarioPrincipal": (propietario_principal["propietario"]),
        "emailPropietario": (propietario_principal["email"]),
        "celularPropietario": (propietario_principal["celular"])
    }