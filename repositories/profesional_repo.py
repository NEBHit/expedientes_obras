from sqlmodel import Session, select
from models.profesional_model import ProfesionalModel
from typing import List, Optional
from sqlalchemy.orm import selectinload

def get_all(session: Session) -> List[ProfesionalModel]:
    return session.exec(select(ProfesionalModel)
                                .options(selectinload(ProfesionalModel.tipoProfesion))  
                                .order_by(ProfesionalModel.apellido)).all()

def get_by_id(session: Session, id: int) -> Optional[ProfesionalModel]:
    return session.get(ProfesionalModel, id)

def get_by_idTipoProfesion(session: Session, id: int) ->  ProfesionalModel:
    return session.exec(select(ProfesionalModel).where(ProfesionalModel.idTipoProfesion == id)).first()

def get_by_cuit(session: Session, id:int, cuil: str) -> List[ProfesionalModel]:
    return session.exec(select(ProfesionalModel).where(ProfesionalModel.idProfesional != id, ProfesionalModel.cuil_cuit == cuil)).all()

def get_by_matricula(session: Session, id:int, matricula: int, idTipoProfesion: int) -> List[ProfesionalModel]:
    return session.exec(select(ProfesionalModel).where(ProfesionalModel.idProfesional != id,
                                                       ProfesionalModel.matricula == matricula,
                                                       ProfesionalModel.idTipoProfesion == idTipoProfesion)).all()

def get_by_solocuit(session: Session, cuil: str) -> List[ProfesionalModel]:
    return session.exec(select(ProfesionalModel).where(ProfesionalModel.cuil_cuit == cuil)).all()

def get_by_solomatricula(session: Session, matricula: int, tipoProfesion: int) -> List[ProfesionalModel]:
    return session.exec(
            select(ProfesionalModel).where(
                ProfesionalModel.matricula == matricula,
                ProfesionalModel.idTipoProfesion == tipoProfesion
            )
        ).all()

def create(session: Session, profesional: ProfesionalModel) -> ProfesionalModel:
    session.add(profesional)
    session.commit()
    session.refresh(profesional)
    return profesional

def update(session: Session, profesional: ProfesionalModel) -> ProfesionalModel:
    session.add(profesional)
    session.commit()
  



                               