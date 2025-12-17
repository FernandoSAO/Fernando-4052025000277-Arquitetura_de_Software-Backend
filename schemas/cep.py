from pydantic import BaseModel
from typing import Optional

class CEPBuscaSchema(BaseModel):
    """ Recebe CEP do frontend
    """
    CEP: str = "123456-000"

class CorreiosRequestSchema(BaseModel):
    """Formato para API dos Correios (ViaCEP)"""
    cep: str
    formato: str = "json"

class CorreiosResponseSchema(BaseModel):
    """ Resposta da consulta da API dos Correios (ViaCEP)
    """    
    CompanyStreetAddress: str
    CompanyNeighborhoodDistrict: str
    CompanyState: str

    erro: Optional[bool] = False

class CorreiosResponseSchema(BaseModel):
    """ Resposta da consulta da API dos Correios (ViaCEP)
    """    
    CompanyStreetAddress: str
    CompanyNeighborhoodDistrict: str
    CompanyState: str

    erro: Optional[bool] = False