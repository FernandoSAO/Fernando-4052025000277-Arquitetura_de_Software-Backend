from pydantic import BaseModel
from typing import Optional, List
from model.payment_invoice import PaymentInvoice

class PaymentInsertInvoiceSchema(BaseModel):
    """ Define como uma nova fatura de PAGAMENTO a ser inserida deve ser representada
    """    
    PaymentInvoiceNumber: str = "240615-001"
    PaymentInvoiceCompanyCNPJ: str = '12.345.678/0001-90'
    PaymentValue: float = 1122.33
    PaymentInvoicePaymentDate: str = '01/02/2023'

class PaymentInvoiceSearchSchema(BaseModel):
    """ Define como deve ser a estrutura que representa a busca. Que será
        feita com base nos filtros: número da fatura, CNPJ da empresa correspondente e status. Apenas status não pode ser null
    """
    PaymentInvoiceNumber: Optional[str] = None
    PaymentInvoiceCompanyCNPJ: Optional[str] = None
    PaymentInvoiceStatus: str

class PaymentInvoiceSearchReturnSchema(BaseModel):
    """ Define como uma fatura de PAGAMENTO será retornada.
    """
    PaymentInvoiceNumber: str = "240615-001"
    PaymentInvoiceCompanyCNPJ: str = '12.345.678/0001-90'
    PaymentValue: float = 1122.33
    PaymentInvoicePaymentDate: str = '01/02/2023'

class PaymentInvoiceSearchReturnListSchema(BaseModel):
    """ Define como uma listagem de faturas será retornada.
    """
    payment_invoices:List[PaymentInvoiceSearchReturnSchema]


class PaymentInvoiceSearchDelSchema(BaseModel):
    """ Define como deve ser a estrutura que representa a busca. Que será
        feita com base nos filtros: número da fatura, CNPJ da empresa correspondente e status. Apenas status não pode ser null
    """
    PaymentInvoiceNumber: str
    PaymentInvoiceCompanyCNPJ: str

class PaymentInvoiceUpdatePaidSchema(BaseModel):
    """ Define como deve ser a estrutura que representa a busca. Que será
        feita com base nos filtros: número da fatura, CNPJ da empresa correspondente e status. Apenas status não pode ser null
    """
    PaymentInvoiceNumber: str
    PaymentInvoiceCompanyCNPJ: str    

def show_payment_invoices(payment_invoices: List[PaymentInvoice]):
    """ Retorna uma lista com representação de faturas de PAGAMENTO.
    """
    result = []
    for invoice in payment_invoices:
        result.append({
            "PaymentInvoiceNumber": invoice.payment_invoice_number,
            "PaymentInvoiceCompanyCNPJ": invoice.payment_company_cnpj,
            "PaymentValue": invoice.payment_value,
            "PaymentInvoicePaymentDate": invoice.payment_payment_date
        })

    return {"payment_invoices": result}