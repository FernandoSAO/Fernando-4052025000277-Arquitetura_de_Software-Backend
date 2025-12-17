from pydantic import BaseModel
from typing import Optional, List
from model.receipt_invoice import ReceiptInvoice

class ReceiptInsertInvoiceSchema(BaseModel):
    """ Define como uma nova fatura de RECEBIMENTO a ser inserida deve ser representada
    """    
    ReceiptInvoiceNumber: str = "240615-001"
    ReceiptInvoiceCompanyCNPJ: str = '12.345.678/0001-90'
    ReceiptValue: float = 1122.33
    ReceiptInvoiceReceiptDate: str = '01/02/2023'

class ReceiptInvoiceSearchSchema(BaseModel):
    """ Define como deve ser a estrutura que representa a busca. Que será
        feita com base nos filtros: número da fatura, CNPJ da empresa correspondente e status. Apenas status não pode ser null
    """
    ReceiptInvoiceNumber: Optional[str] = None
    ReceiptInvoiceCompanyCNPJ: Optional[str] = None
    ReceiptInvoiceStatus: str

class ReceiptInvoiceSearchReturnSchema(BaseModel):
    """ Define como uma fatura de RECEBIMENTO será retornada.
    """
    ReceiptInvoiceNumber: str = "240615-001"
    ReceiptInvoiceCompanyCNPJ: str = '12.345.678/0001-90'
    ReceiptValue: float = 1122.33
    ReceiptInvoiceReceiptDate: str = '01/02/2023'

class ReceiptInvoiceSearchReturnListSchema(BaseModel):
    """ Define como uma listagem de faturas será retornada.
    """
    receipt_invoices:List[ReceiptInvoiceSearchReturnSchema]


class ReceiptInvoiceSearchDelSchema(BaseModel):
    """ Define como deve ser a estrutura que representa a busca. Que será
        feita com base nos filtros: número da fatura, CNPJ da empresa correspondente e status. Apenas status não pode ser null
    """
    ReceiptInvoiceNumber: str
    ReceiptInvoiceCompanyCNPJ: str

class ReceiptInvoiceUpdatePaidSchema(BaseModel):
    """ Define como deve ser a estrutura que representa a busca. Que será
        feita com base nos filtros: número da fatura, CNPJ da empresa correspondente e status. Apenas status não pode ser null
    """
    ReceiptInvoiceNumber: str
    ReceiptInvoiceCompanyCNPJ: str   

def show_receipt_invoices(receipt_invoices: List[ReceiptInvoice]):
    """ Retorna uma lista com representação de faturas de RECEBIMENTO.
    """
    result = []
    for invoice in receipt_invoices:
        result.append({
            "ReceiptInvoiceNumber": invoice.receipt_invoice_number,
            "ReceiptInvoiceCompanyCNPJ": invoice.receipt_company_cnpj,
            "ReceiptValue": invoice.receipt_value,
            "ReceiptInvoiceReceiptDate": invoice.receipt_receipt_date
        })

    return {"receipt_invoices": result}