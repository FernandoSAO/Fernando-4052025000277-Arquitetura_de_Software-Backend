from sqlalchemy import Column, String, Integer, DateTime, Float, ForeignKey, PrimaryKeyConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
from typing import Union

from  model import Base

class ReceiptInvoice(Base):

    __tablename__ = 'ReceiptInvoiceTable'

    receipt_invoice_number = Column(String(40))
    receipt_company_cnpj = Column(String(40), ForeignKey('CompaniesTable.company_cnpj'))
    receipt_value = Column(Float)
    receipt_payment_date = Column(Integer)
    receipt_paid_date = Column(DateTime, nullable=True)
    receipt_insertion_date = Column(DateTime, default=datetime.now)

    __table_args__ = (
        PrimaryKeyConstraint('receipt_invoice_number', 'receipt_company_cnpj'),
    )

    def __init__(self, receipt_invoice_number:str, receipt_company_cnpj:str, receipt_value:float,
                receipt_payment_date:int):
        """
        Cria uma Fatura

        Arguments:
            invoice_number: código da fatura, pode conter letras e/ou números, componente da PrimaryKey
            company_cnpj: cnpj da empresa para qual é o recebimento, precisa estar presente na tabela companies,
                chave estrangeira para a tabela CompaniesTable, componente da PrimaryKey
            value: valor a ser pago
            receipt_date: data limite de quando o recebimento deverá ser feito

            paid_date: data de quando a fatura foi paga
            insertion_date: data de quando a fatura foi inserida
        """
        self.receipt_invoice_number = receipt_invoice_number
        self.receipt_company_cnpj = receipt_company_cnpj
        self.receipt_value = receipt_value
        self.receipt_payment_date = receipt_payment_date

    def mark_as_paid(self, paid_date: datetime = None):
        """
        Marca a fatura como paga
        
        Arguments:
            paid_date: Data do recebimento, usa a data atual.
        """

        receipt_paid_date = datetime.now()
        self.receipt_paid_date = receipt_paid_date