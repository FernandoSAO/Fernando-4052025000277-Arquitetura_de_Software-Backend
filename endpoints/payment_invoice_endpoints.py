from flask_openapi3 import Tag
from sqlalchemy.exc import IntegrityError
from sqlalchemy import desc
from model import Session, Company, PaymentInvoice
from logger import logger
from schemas import *
from utilities import date_utilities
from datetime import datetime
from flask import Flask, request, jsonify

# definindo a tag
payment_invoice_tag = Tag(name="Fatura de Pagamento", description="Adição, visualização e remoção de faturas de pagamento na base")

def configure_payment_invoice_endpoints(app):
    """
    Configura rotas relacionadas a faturas de Pagamento
    """

    @app.post('/addPaymentInvoice', tags=[payment_invoice_tag],
              responses={"200": SuccessSchema, "409": ErrorSchema, "400": ErrorSchema})
    def add_payment_invoice(form: PaymentInsertInvoiceSchema):
        """Adiciona uma nova fatura de Pagamento à base de dados"""

        # valida data
        try:
            payment_date_iso = date_utilities.validate_convert_date(form.PaymentInvoicePaymentDate)
        except ValueError as e:
            logger.warning(f"Data inválida: {str(e)}")
            return {"message": str(e), "field": "PaymentInvoicePaymentDate"}, 400

        invoice = PaymentInvoice(
            payment_invoice_number=form.PaymentInvoiceNumber,
            payment_company_cnpj=form.PaymentInvoiceCompanyCNPJ,
            payment_value=form.PaymentValue,
            payment_payment_date=payment_date_iso
        )

        logger.debug(f"Adicionando fatura de pagamento número '{invoice.payment_invoice_number}'")

        try:
            session = Session()

            # verifica empresa
            existing_company = session.query(Company).filter(
                Company.company_cnpj == invoice.payment_company_cnpj
            ).first()

            if not existing_company:
                error_msg = f"Empresa de CNPJ {form.PaymentInvoiceCompanyCNPJ} não cadastrada! Cadastre primeiro."
                logger.warning(error_msg)
                return {"message": error_msg}, 409

            # verifica duplicata
            existing_invoice = session.query(PaymentInvoice).filter(
                PaymentInvoice.payment_invoice_number == invoice.payment_invoice_number,
                PaymentInvoice.payment_company_cnpj == invoice.payment_company_cnpj
            ).first()

            if existing_invoice:
                error_msg = f"Fatura {form.PaymentInvoiceNumber} da empresa CNPJ {form.PaymentInvoiceCompanyCNPJ} já cadastrada!"
                logger.warning(error_msg)
                return {"message": error_msg}, 409

            session.add(invoice)
            session.commit()

            logger.debug(f"Fatura de pagamento '{form.PaymentInvoiceNumber}' adicionada com sucesso")
            return {"message": "Fatura de pagamento cadastrada com sucesso!"}, 200

        except Exception as e:
            logger.error(f"Erro ao salvar fatura de pagamento: {str(e)}")
            return {"message": "Erro ao salvar nova fatura de pagamento"}, 400

    # listagem das faturas de pagamento como a opção de filtragem
    @app.get('/getPaymentInvoicesByFilters', tags=[payment_invoice_tag],
             responses={"200": PaymentInvoiceSearchReturnSchema, "404": ErrorSchema})
    def get_payment_invoices_by_filters(query: PaymentInvoiceSearchSchema):
        """Busca fatura de Pagamento pelo número e CNPJ"""

        payment_invoice_number = query.PaymentInvoiceNumber
        payment_invoice_company_cnpj = query.PaymentInvoiceCompanyCNPJ
        payment_invoice_status = query.PaymentInvoiceStatus

        logger.debug(f"Buscando faturas com número={payment_invoice_number}, cnpj={payment_invoice_company_cnpj}, status={payment_invoice_status}")

        # inicia sessão e query
        session = Session()
        invoices_query = session.query(PaymentInvoice).order_by(desc(PaymentInvoice.payment_payment_date))

        # Validação de status
        valid_status = ["aberta", "fechada", "atrasada", "todas"]

        if query.PaymentInvoiceStatus not in valid_status:
            msg = "Status inválido!!"
            logger.warning(msg)
            return {"message": msg}, 404

        # Filtra pelo número da fatura se preenchido
        if payment_invoice_number:
            invoices_query = invoices_query.filter(PaymentInvoice.payment_invoice_number == payment_invoice_number)


        # Filtra pelo CNPJ se preenchido
        if payment_invoice_company_cnpj:
            invoices_query = invoices_query.filter(PaymentInvoice.payment_company_cnpj == payment_invoice_company_cnpj)

        # Filtra pelo status (todas não precisa de filtro)
        today_int = int(datetime.now().strftime("%Y%m%d"))
        if payment_invoice_status == "aberta":
            invoices_query = invoices_query.filter(PaymentInvoice.payment_paid_date == None)
        elif payment_invoice_status == "fechada":
            invoices_query = invoices_query.filter(PaymentInvoice.payment_paid_date != None)
        elif payment_invoice_status == "atrasada":
            invoices_query = invoices_query.filter(
                PaymentInvoice.payment_paid_date == None,
                PaymentInvoice.payment_payment_date < today_int
            )
            
        # Executa query
        invoices = invoices_query.all()

        if not invoices:
            msg = "Fatura de pagamento não encontrada!"
            logger.warning(msg)
            return {"message": msg}, 404
        

        result = []
        
        # define status de cada fatura (atrasada, aberta, fechada)
        for inv in invoices:
            if inv.payment_paid_date is not None:
                status = "fechada"
            elif inv.payment_payment_date < today_int:
                status = "atrasada"
            else:
                status = "aberta"

            date_str = str(inv.payment_payment_date)  # "20251210"
            date_str = f"{date_str[6:8]}/{date_str[4:6]}/{date_str[0:4]}"

            result.append({
                "PaymentInvoiceNumber": inv.payment_invoice_number,
                "PaymentInvoiceCompanyCNPJ": inv.payment_company_cnpj,
                "PaymentValue": inv.payment_value,
                "PaymentInvoicePaymentDate": date_str,
                "PaymentInvoiceStatus": status
            })

        return {"payment_invoices": result}, 200

    # deleta uma fatura a partir do par número e cnpj
    @app.delete('/deletePaymentInvoice', tags=[payment_invoice_tag],
                responses={"200": SuccessSchema, "404": ErrorSchema})
    def delete_payment_invoice(query: PaymentInvoiceSearchDelSchema):
        """Deleta uma fatura de pagamento"""

        invoice_number = query.PaymentInvoiceNumber
        company_cnpj = query.PaymentInvoiceCompanyCNPJ

        logger.debug(f"Deletando fatura {invoice_number} do CNPJ {company_cnpj}")

        session = Session()

        try:
            invoice = session.query(PaymentInvoice).filter(
                PaymentInvoice.payment_invoice_number == invoice_number,
                PaymentInvoice.payment_company_cnpj == company_cnpj
            ).first()

            if not invoice:
                msg = f"Fatura {invoice_number} do CNPJ {company_cnpj} não encontrada!"
                logger.warning(msg)
                return {"message": msg}, 404

            session.delete(invoice)
            session.commit()

            return {"message": "Fatura de pagamento removida com sucesso!"}, 200

        except Exception as e:
            session.rollback()
            logger.error(f"Erro ao deletar fatura: {str(e)}")
            return {"message": "Erro ao deletar fatura"}, 500

        finally:
            session.close()

    # da uma fatura como paga a partir do par número e cnpj
    @app.patch('/markPaymentInvoicePaid', tags=[payment_invoice_tag],
                responses={"200": SuccessSchema, "404": ErrorSchema})
    def mark_payment_invoice_paid(query: PaymentInvoiceUpdatePaidSchema):
        """Da uma fatura de pagamento como paga"""

        invoice_number = query.PaymentInvoiceNumber
        company_cnpj = query.PaymentInvoiceCompanyCNPJ

        logger.debug(f"Dando a fatura {invoice_number} do CNPJ {company_cnpj} como paga")

        session = Session()

        try:
            invoice = session.query(PaymentInvoice).filter(
                PaymentInvoice.payment_invoice_number == invoice_number,
                PaymentInvoice.payment_company_cnpj == company_cnpj
            ).first()

            if not invoice:
                msg = f"Fatura {invoice_number} do CNPJ {company_cnpj} não encontrada!"
                logger.warning(msg)
                return {"message": msg}, 404
            
            if invoice.payment_paid_date is not None:
                msg = f"Fatura {invoice_number} do CNPJ {company_cnpj} já foi dada como paga!"
                logger.warning(msg)
                return {"message": msg}, 409
                
            invoice.mark_as_paid()  # marca como paga usando a lógica do modelo
            session.commit()

            return {"message": "Fatura de pagamento dada como paga com sucesso!"}, 200

        except Exception as e:
            session.rollback()
            logger.error(f"Erro ao dar a fatura como paga: {str(e)}")
            return {"message": "Erro ao dar a fatura como paga"}, 500

        finally:
            session.close()

    return app


__all__ = ['configure_payment_invoice_endpoints', 'payment_invoice_tag']
