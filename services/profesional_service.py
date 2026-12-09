from sqlmodel import Session
from typing import List, Optional
from models.profesional_model import ProfesionalModel
from repositories import profesional_repo
from repositories import expediente_repo

class ProfesionalService:
    # Helper para convertir campos vacíos a None
    def clean_int(value):
        return int(value) if isinstance(value, int) or (isinstance(value, str) and value.strip().isdigit()) else None
    
    def __init__(self, session: Session):
        self.session = session

    def listar_profesionales(self) -> List[ProfesionalModel]:
        return profesional_repo.get_all(self.session)  

    def obtener_profesional_por_id(self, id: int) -> Optional[ProfesionalModel]:
        return profesional_repo.get_by_id(self.session, id)

    def crear_profesional(self, nuevoProfesional: ProfesionalModel) -> ProfesionalModel:
        # Validar que la matricula no esté repetido en otro profesional
        profesionales_repetidos = profesional_repo.get_by_solomatricula(self.session, nuevoProfesional.matricula, nuevoProfesional.idTipoProfesion)
        
        if profesionales_repetidos:
            return "matriculaRepetido"
        
        # Validar que el cuil_cuit no esté repetido en otro profesional
        if (nuevoProfesional.cuil_cuit != ""):
            profesionales_repetidos = profesional_repo.get_by_solocuit(self.session,nuevoProfesional.cuil_cuit)

            if profesionales_repetidos:
                return "cuilRepetido"
        
        profesional_repo.create(self.session, nuevoProfesional)

        return "exito"
    
    def actualizar_profesional(self, updateProfesional: ProfesionalModel) -> Optional[ProfesionalModel]:

        profesional = profesional_repo.get_by_id(self.session, updateProfesional.idProfesional)
        if not profesional:
            return "noExiste"
        
        # Validar que la matrícula no esté repetida en otro profesional del mismo tipo de profesión
        if updateProfesional.matricula is not None:
            matriculas_repetidas = profesional_repo.get_by_matricula(
                self.session,
                updateProfesional.idProfesional,
                updateProfesional.matricula,
                profesional.idTipoProfesion
            )
            if matriculas_repetidas:
                return "matriculaRepetido"

        # Validar que el cuil_cuit no esté repetido en otro profesional
        if (updateProfesional.cuil_cuit != ""):
            # Validar que el cuil_cuit no esté repetido en otro profesional
            profesionales_repetidos = profesional_repo.get_by_cuit(self.session, updateProfesional.idProfesional, updateProfesional.cuil_cuit)
            if profesionales_repetidos:
                return "cuilRepetido"
      
        # Actualizar campos manualmente
        profesional.nombre = updateProfesional.nombre
        profesional.apellido = updateProfesional.apellido
        profesional.razonSocial = updateProfesional.razonSocial
        profesional.cuil_cuit = updateProfesional.cuil_cuit
        profesional.calle = updateProfesional.calle
        profesional.nroCalle = updateProfesional.nroCalle
        profesional.nroDpto = updateProfesional.nroDpto
        profesional.piso = updateProfesional.piso
        profesional.areaCelular = updateProfesional.areaCelular
        profesional.nroCelular = updateProfesional.nroCelular
        profesional.matricula = updateProfesional.matricula
        profesional.email = updateProfesional.email
        #profesional.idTipoProfesion = updateProfesional.idTipoProfesion

        profesional_repo.update(self.session, profesional)        
  
        return "exito"
            
    def eliminar_profesional(self, id: int) -> bool:
        profesional = profesional_repo.get_by_id(self.session, id)
        if not profesional:
            return False
        
        # Verificar si hay Expedientes que usen este tipo
        expedientes = expediente_repo.get_by_idProfesional(self.session,profesional.idProfesional)

        if expedientes is not None:
            return "relacionado"  #existen expedientes con el profesional
        else:
            profesional_repo.delete(self.session, profesional)
            return "exito"
    

       