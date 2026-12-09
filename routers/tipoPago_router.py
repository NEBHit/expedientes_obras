from fastapi import APIRouter, Depends, Body, Form, Request,status
from typing import List
from sqlmodel import Session
from fastapi.responses import RedirectResponse,JSONResponse
from fastapi.templating import Jinja2Templates

from models.tipoPago_model import TipoPagoModel
from services.tipoPago_service import TipoPagoService

from config.conexion import get_session

router = APIRouter()
templates = Jinja2Templates(directory="templates")

@router.get("/tiposPagos", response_model=List[TipoPagoModel])
async def get_tiposPagos(request: Request, session: Session = Depends(get_session)):
        
    service = TipoPagoService(session)  
    tiposPagos = service.listar_TipoPagos() 
   
    return templates.TemplateResponse("listar_tiposPagos.html", { 
        "request": request,
        "tiposPagos": tiposPagos
    })

@router.get("/agregar_TipoPago", response_model=TipoPagoModel)
async def agregar_TipoPago_get(request: Request, session: Session = Depends(get_session)):
    return templates.TemplateResponse("agregar_TipoPago.html",{"request":request})

                                      
@router.post("/agregar_TipoPago", response_model=TipoPagoModel)
async def agregar_TipoPago_post(
    request: Request,
    nombre : str = Form(...),
    descripcion: str = Form(...),
    session: Session = Depends(get_session)
):
    nuevo_TipoPago = TipoPagoModel(
        nombre=nombre,
        descripcion=descripcion,
        idUsuarioCrear=request.session["user_id"])
    
    service = TipoPagoService(session) 
    service.crear_tipoExpediente(nuevo_TipoPago) 
  
    return RedirectResponse("/tiposPagos", status_code=303)

@router.put("/TipoPago/{idTipoPago}", response_model=TipoPagoModel)
async def update_TipoPago(
    idTipoPago: int,
    TipoPago_data: dict = Body(...),
    session: Session = Depends(get_session)
):
    TipoPago = session.get(TipoPagoModel, idTipoPago)
    if not TipoPago:
        return {"error": "Tipo de Pago no encontrado"}
    
    TipoPago.nombre = TipoPago_data["nombre"]
    TipoPago.descripcion = TipoPago_data.get("descripcion", "")
    
    service = TipoPagoService(session)  
    service.actualizar_TipoPago(TipoPago)  
     
    return TipoPago


@router.delete("/TipoPago/{idTipoPago}")
async def delete_TipoPago(
    idTipoPago: int,
    session: Session = Depends(get_session)
):
    service = TipoPagoService(session)
    exito = service.eliminar_TipoPago(idTipoPago)

    if exito == "no existe":
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"error": "Tipo Pago no encontrado"}
        )
    elif exito == "relacionado":
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={"error": "No se puede eliminar el Tipo Pago porque está asignado a algún expediente"}
        )
    else:
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"message": "Tipo Pago eliminado exitosamente"}
        )