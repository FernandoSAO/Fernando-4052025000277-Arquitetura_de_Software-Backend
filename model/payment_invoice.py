from sqlalchemy import Column, String, Integer, DateTime, Float, ForeignKey, PrimaryKeyConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
from typing import Union

from  model import Base

class PaymentInvoice(Base):

    __tablename__ = 'PaymentInvoiceTable'

    payment_invoice_number = Column(String(40))
    payment_company_cnpj = Column(String(40), ForeignKey('CompaniesTable.company_cnpj'))
    payment_value = Column(Float)
    payment_payment_date = Column(Integer)
    payment_paid_date = Column(DateTime, nullable=True)
    payment_insertion_date = Column(DateTime, default=datetime.now)

    __table_args__ = (
        PrimaryKeyConstraint('payment_invoice_number', 'payment_company_cnpj'),
    )

    def __init__(self, payment_invoice_number:str, payment_company_cnpj:str, payment_value:float,
                payment_payment_date:int):
        """
        Cria uma Fatura

        Arguments:
            invoice_number: código da fatura, pode conter letras e/ou números, componente da PrimaryKey
            company_cnpj: cnpj da empresa para qual é o pagamento, precisa estar presente na tabela companies,
                chave estrangeira para a tabela CompaniesTable, componente da PrimaryKey
            value: valor a ser pago
            payment_date: data limite de quando o pagamento deverá ser feito

            paid_date: data de quando a fatura foi paga
            insertion_date: data de quando a fatura foi inserida
        """
        self.payment_invoice_number = payment_invoice_number
        self.payment_company_cnpj = payment_company_cnpj
        self.payment_value = payment_value
        self.payment_payment_date = payment_payment_date

    def mark_as_paid(self, paid_date: datetime = None):
        """
        Marca a fatura como paga
        
        Arguments:
            paid_date: Data do pagamento, usa a data atual.
        """

        payment_paid_date = datetime.now()
        self.payment_paid_date = payment_paid_date