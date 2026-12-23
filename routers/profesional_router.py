from fastapi import APIRouter, Depends, Body, Form
from typing import List, Optional
import re
from sqlmodel import Session

from models.profesional_model import ProfesionalModel
from services.profesional_service import ProfesionalService
from services.tipoProfesion_service import TipoProfesionService

from fastapi.responses import JSONResponse
from fastapi import Request
from config.conexion import get_session
from fastapi.templating import Jinja2Templates
from fastapi import status

from utils.profesional import to_int

router = APIRouter()

templates = Jinja2Templates(directory="templates")

REGEX_EMAIL = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]{2,}$")


def _validar_emails_profesional(email_ppal: Optional[str], email_alt: Optional[str]):
    ppal = (email_ppal or "").strip().lower()
    alt = (email_alt or "").strip().lower()

    if not ppal:
        return None, None, "El E-mail Principal es obligatorio."
    if not REGEX_EMAIL.match(ppal):
        return None, None, "El E-mail Principal no tiene un formato válido (ej: nombre@gmail.com)."

    if alt:
        if not REGEX_EMAIL.match(alt):
            return None, None, "El E-mail Alternativo no tiene un formato válido (ej: nombre@gmail.com)."
        if alt == ppal:
            return None, None, "El E-mail Alternativo no puede ser igual al E-mail Principal."
    else:
        alt = None

    return ppal, alt, None

@router.get("/profesionales", response_model=List[ProfesionalModel])
async def get_profesionales(request: Request, session: Session = Depends(get_session)):

    service = ProfesionalService(session)  
    profesionales = service.listar_profesionales()
    
    serviceTipo = TipoProfesionService(session)  
    tiposProfesiones = serviceTipo.listar_tipoProfesiones() 
          
    return templates.TemplateResponse("listar_profesionales.html", { 
        "request": request,
        "profesionales": profesionales,
        "tiposProfesiones": tiposProfesiones
    })

@router.get("/agregar_profesional", response_model=ProfesionalModel)
async def agregar_profesional_get(request: Request, session: Session = Depends(get_session)):
    return templates.TemplateResponse("agregar_profesional.html",{"request":request})
                                      
@router.post("/agregar_profesional", response_model=ProfesionalModel)
async def agregar_profesional_post(
    
    request: Request,
    cuil_cuit : str = Form(...),
    nombre : str = Form(...),
    apellido: str = Form(...),
    razonSocial : str = Form(default=None),
    calle : str = Form(default=None),
    nroCalle : Optional[str] = Form(None),
    nroDpto : str = Form(default=None),
    piso : str = Form(default=None),
    areaCelular : Optional[str] = Form(None),
    nroCelular : Optional[str] = Form(None),
    matricula : str = Form(default=None),
    email : str = Form(...),
    emailAlternativo : Optional[str] = Form(default=None),
    idTipoProfesion : int = Form(...),  # debe ser int
      
    session: Session = Depends(get_session)
):
    email_limpio, email_alt_limpio, error_email = _validar_emails_profesional(email, emailAlternativo)
    if error_email:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"error": error_email}
        )

    nro_calle_int = to_int(nroCalle)
    area_celular_int = to_int(areaCelular)
    nro_celular_int = to_int(nroCelular)
    matricula_int = to_int(matricula)

    nuevo_profesional = ProfesionalModel(
        cuil_cuit = cuil_cuit,
        nombre  = nombre,
        apellido = apellido,
        razonSocial  = razonSocial,
        calle  = calle,
        nroCalle  = nro_calle_int,
        nroDpto  = nroDpto,
        piso  = piso,
        areaCelular  = area_celular_int,
        nroCelular  = nro_celular_int,
        matricula  = matricula_int,
        email  = email_limpio,
        emailAlternativo = email_alt_limpio,
        idTipoProfesion = idTipoProfesion,
        idUsuarioCrear=request.session["user_id"]   
        )
    
    service = ProfesionalService(session)  
    exito = service.crear_profesional(nuevo_profesional)  

    if exito == "noExiste":
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"error": "Profesional no encontrado"}
            )
    elif exito == "matriculaRepetido":
            return JSONResponse(
                status_code=status.HTTP_409_CONFLICT,
                content={"error": "La Matrícula ingresada ya fue asignada a un Profesional. Verifique la información."}
            )
    elif exito == "cuilRepetido":
            return JSONResponse(
                status_code=status.HTTP_409_CONFLICT,
                content={"error": "El Cuil/Cuit ingresado ya fue asignado a un Profesional. Verifique la información."}
            )
    elif exito == "personaRepetida":
            return JSONResponse(
                status_code=status.HTTP_409_CONFLICT,
                content={"error": "Ya existe un Profesional registrado con el mismo Nombre y Apellido. Verifique la información."}
            )
    else:
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"message": "Profesional agregado exitosamente"}
        )
    
    
    
@router.put("/profesional/{idProfesional}", response_model=ProfesionalModel)
async def update_profesional(
    idProfesional: int,
    profesional_data: dict = Body(...),
    session: Session = Depends(get_session)
):
    
     # Convertir campos vacíos a None
    def clean_int(value):
        return int(value) if isinstance(value, int) or (isinstance(value, str) and value.strip().isdigit()) else None

    email_limpio, email_alt_limpio, error_email = _validar_emails_profesional(
        profesional_data.get("email"),
        profesional_data.get("emailAlternativo")
    )
    if error_email:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"error": error_email}
        )
    
    profesional = ProfesionalModel(
        idProfesional = idProfesional,
        cuil_cuit = profesional_data["cuil_cuit"],
        nombre = profesional_data["nombre"],
        apellido = profesional_data["apellido"],
        razonSocial = profesional_data.get("razonSocial"),
        calle = profesional_data.get("calle"),
        nroCalle = clean_int(profesional_data.get("nroCalle")),
        nroDpto = profesional_data.get("nroDpto"),
        piso = profesional_data.get("piso"),
        areaCelular = clean_int(profesional_data.get("areaCelular")),
        nroCelular = clean_int(profesional_data.get("nroCelular")),
        matricula = clean_int(profesional_data.get("matricula")),
        email = email_limpio,
        emailAlternativo = email_alt_limpio,
        #idTipoProfesion = clean_int(profesional_data.get("idTipoProfesion"))
    )

    service = ProfesionalService(session)  
    exito = service.actualizar_profesional(profesional)  

    if exito == "noExiste":
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"error": "Profesional no encontrado"}
            )
    elif exito == "matriculaRepetido":
            return JSONResponse(
                status_code=status.HTTP_409_CONFLICT,
                content={"error": "La Matrícula ingresada ya fue asignada a un Profesional con el mismo Tipo de Profesión. Verifique la información."}
            )
    elif exito == "cuilRepetido":
            return JSONResponse(
                status_code=status.HTTP_409_CONFLICT,
                content={"error": "El Cuil/Cuit ingresado ya fue asignado a un Profesional. Verifique la información."}
            )
    elif exito == "personaRepetida":
            return JSONResponse(
                status_code=status.HTTP_409_CONFLICT,
                content={"error": "Ya existe otro Profesional registrado con el mismo Nombre y Apellido. Verifique la información."}
            )
    else:
            return JSONResponse(
                status_code=status.HTTP_200_OK,
                content={"message": "Profesional modificado exitosamente"}
            )
        

@router.delete("/profesional/{idProfesional}")
async def delete_profesional(
    idProfesional: int,
    session: Session = Depends(get_session)
):
    service = ProfesionalService(session)
    exito = service.eliminar_profesional(idProfesional)

    if exito == "no existe":
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"error": "Profesional no encontrado"}
        )
    elif exito == "relacionado":
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={"error": "No se puede eliminar el Profesional porque está asignado a algún expediente"}
        )
    else:
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"message": "Profesional eliminado exitosamente"}
        )


