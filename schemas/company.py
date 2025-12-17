from pydantic import BaseModel
from typing import Optional, List
from model.company import Company

class CompanyInsertSchema(BaseModel):
    """ Define como uma nova empresa a ser inserida deve ser representada
    """    
    CompanyCNPJ: str = "12.345.678/0001-90"
    CompanyCorporateName: str = "Razão Social"
    CompanyTradeName: str = "Nome Fantasia"
    CompanyResponsible: str = "Responsável"
    CompanyEmail: str = "E-mail"
    CompanyPhone: str = "Telefone"
    CompanyCEP: str = "CEP"
    CompanyStreetAddress: str = "Logradouro"
    CompanyNeighborhoodDistrict: str = "Bairro/Distrito"
    CompanyState: str = "UF"
    CompanyAddressComplement: str = "Complemento"

class CompaniesSearchSchema(BaseModel):
    """ Define como deve ser a estrutura que representa a busca. Que será
        feita, com base no CNPJ , Nome Fantasia ou Razão Social. Caso todos vazios retorna todas as empresas
    """
    CompanyCNPJ: Optional[str] = None
    CompanyTradeName: Optional[str] = None
    CompanyCorporateName: Optional[str] = None

class CompanySearchReturnSchema(BaseModel):
    """ Define como uma emore será retornada: company.
    """

    CompanyCNPJ: str
    CompanyCorporateName: str
    CompanyTradeName: str
    PaymentInvoiceCount: int
    ReceiptInvoiceCount: int

class CompanySearchReturnListSchema(BaseModel):
    """ Define como uma listagem de empresas será retornada.
    """
    companies:List[CompanySearchReturnSchema]

class CompanySearchDelSchema(BaseModel):
    """ Define como deve ser a estrutura que representa a busca. Que será
        feita com base nos filtros: número da fatura, CNPJ da empresa correspondente e status. Apenas status não pode ser null
    """
    CompanyCNPJ: str

def show_companies(Companies: List[Company], number_invoices: dict):
    """ Retorna uma representação de empresas seguindo o schema definido em
        CompanyViewSchema.
    """
    result = []
    for Company in Companies:
        result.append({
            "CompanyCNPJ": Company.company_cnpj,
            "CompanyTradeName": Company.company_trade_name,
            "CompanyCorporateName": Company.company_corporate_name,
            "PaymentInvoiceCount": number_invoices[Company.company_cnpj]["payment"],
            "ReceiptInvoiceCount": number_invoices[Company.company_cnpj]["receipt"]
        })

    return {"companies": result}


