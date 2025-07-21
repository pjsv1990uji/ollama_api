from pydantic import BaseModel

class InformeClasificado(BaseModel):
    cobertura: str
    danos: str
    origen: str
    causas: str
    circunstancias: str
    conclusiones: str
    recobro: str
    gestion: str
    terceros: str
    valoracion: str
    observaciones: str