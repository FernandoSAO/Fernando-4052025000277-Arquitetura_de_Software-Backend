from sqlalchemy import Column, String, Integer, DateTime, Float
from sqlalchemy.orm import relationship
from datetime import datetime
from typing import Union

from  model import Base

class Company(Base):

    __tablename__ = 'CompaniesTable'

    company_cnpj = Column(String(40), unique=True, primary_key=True)
    company_corporate_name = Column(String(40), unique=True)
    company_trade_name = Column(String(40))
    company_cep = Column(String(40))
    company_street_address = Column(String(40))
    company_neighborhood_district = Column(String(40))
    company_state = Column(String(40))
    company_address_complement = Column(String(40))
    company_responsible: str = Column(String(40))
    company_email: str = Column(String(40))
    company_phone: str = Column(String(40))
    insertion_date = Column(DateTime, default=datetime.now)

    def __init__(self, company_cnpj: str, company_corporate_name: str, company_trade_name: str,
        company_cep: str, company_street_address: str, company_neighborhood_district: str,
        company_state: str, company_address_complement: str, company_responsible: str,
        company_email: str, company_phone: str, insertion_date: Union[datetime, None] = None):
        """
        Registra uma empresa

        Argumentos:
            company_cnpj: CNPJ da empresa, valor único na tabela, chave primária
            company_corporate_name: Razão social da empresa, valor único na tabela
            company_trade_name: Nome fantasia da empresa
            company_cep: CEP da empresa
            company_street_address: Logradouro/endereço da empresa
            company_neighborhood_district: Bairro/distrito da empresa
            company_state: Estado (UF) da empresa
            company_address_complement: Complemento do endereço
            company_responsible: Pessoa responsável pela empresa
            company_email: E-mail da empresa
            company_phone: Telefone da empresa
            insertion_date: data de quando a empresa foi inserida na base
        """
        self.company_cnpj = company_cnpj
        self.company_corporate_name = company_corporate_name
        self.company_trade_name = company_trade_name
        self.company_cep = company_cep
        self.company_street_address = company_street_address
        self.company_neighborhood_district = company_neighborhood_district
        self.company_state = company_state
        self.company_address_complement = company_address_complement
        self.company_responsible = company_responsible
        self.company_email = company_email
        self.company_phone = company_phone
        
        if insertion_date:
            self.insertion_date = insertion_date
