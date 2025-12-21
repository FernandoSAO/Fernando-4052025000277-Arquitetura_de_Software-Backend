from flask_openapi3 import Tag
from sqlalchemy.exc import IntegrityError
from sqlalchemy import desc
from model import Session, Company, ReceiptInvoice
from logger import logger
from schemas import *
from utilities import date_utilities
from datetime import datetime
from flask import Flask, request, jsonify

# definindo a tag
receipt_invoice_tag = Tag(name="Fatura de Recebimento", description="Adição, visualização e remoção de faturas de recebimento na base")

def configure_receipt_invoice_endpoints(app):
    """
    Configura rotas relacionadas a faturas de Recebimento
    """

    @app.post('/addReceiptInvoice', tags=[receipt_invoice_tag],
              responses={"200": SuccessSchema, "409": ErrorSchema, "400": ErrorSchema})
    def add_receipt_invoice(form: ReceiptInsertInvoiceSchema):
        """Adiciona uma nova fatura de Recebimento à base de dados"""

        # valida data
        try:
            receipt_date_iso = date_utilities.validate_convert_date(form.ReceiptInvoiceReceiptDate)
        except ValueError as e:
            logger.warning(f"Data inválida: {str(e)}")
            return {"message": str(e), "field": "ReceiptInvoiceReceiptDate"}, 400

        invoice = ReceiptInvoice(
            receipt_invoice_number=form.ReceiptInvoiceNumber,
            receipt_company_cnpj=form.ReceiptInvoiceCompanyCNPJ,
            receipt_value=form.ReceiptValue,
            receipt_payment_date=receipt_date_iso
        )

        logger.debug(f"Adicionando fatura de recebimento número '{invoice.receipt_invoice_number}'")

        try:
            session = Session()

            # verifica empresa
            existing_company = session.query(Company).filter(
                Company.company_cnpj == invoice.receipt_company_cnpj
            ).first()

            if not existing_company:
                error_msg = f"Empresa de CNPJ {form.ReceiptInvoiceCompanyCNPJ} não cadastrada! Cadastre primeiro."
                logger.warning(error_msg)
                return {"message": error_msg}, 409

            # verifica duplicata
            existing_invoice = session.query(ReceiptInvoice).filter(
                ReceiptInvoice.receipt_invoice_number == invoice.receipt_invoice_number,
                ReceiptInvoice.receipt_company_cnpj == invoice.receipt_company_cnpj
            ).first()

            if existing_invoice:
                error_msg = f"Fatura {form.ReceiptInvoiceNumber} da empresa CNPJ {form.ReceiptInvoiceCompanyCNPJ} já cadastrada!"
                logger.warning(error_msg)
                return {"message": error_msg}, 409

            session.add(invoice)
            session.commit()

            logger.debug(f"Fatura de recebimento '{form.ReceiptInvoiceNumber}' adicionada com sucesso")
            return {"message": "Fatura de recebimento cadastrada com sucesso!"}, 200

        except Exception as e:
            logger.error(f"Erro ao salvar fatura de recebimento: {str(e)}")
            return {"message": "Erro ao salvar nova fatura de recebimento"}, 400

    # listagem das faturas de recebimento como a opção de filtragem
    @app.get('/getReceiptInvoicesByFilters', tags=[receipt_invoice_tag],
             responses={"200": ReceiptInvoiceSearchReturnSchema, "404": ErrorSchema})
    def get_receipt_invoices_by_filters(query: ReceiptInvoiceSearchSchema):
        """Busca fatura de Recebimento pelo número e CNPJ"""

        receipt_invoice_number = query.ReceiptInvoiceNumber
        receipt_invoice_company_cnpj = query.ReceiptInvoiceCompanyCNPJ
        receipt_invoice_status = query.ReceiptInvoiceStatus

        logger.debug(f"Buscando faturas com número={receipt_invoice_number}, cnpj={receipt_invoice_company_cnpj}, status={receipt_invoice_status}")

        # inicia sessão e query
        session = Session()
        invoices_query = session.query(ReceiptInvoice).order_by(desc(ReceiptInvoice.receipt_payment_date))

        # Validação de status
        valid_status = ["aberta", "fechada", "atrasada", "todas"]

        if query.ReceiptInvoiceStatus not in valid_status:
            msg = "Status inválido!!"
            logger.warning(msg)
            return {"message": msg}, 404

        # Filtra pelo número da fatura se preenchido
        if receipt_invoice_number:
            invoices_query = invoices_query.filter(ReceiptInvoice.receipt_invoice_number == receipt_invoice_number)


        # Filtra pelo CNPJ se preenchido
        if receipt_invoice_company_cnpj:
            invoices_query = invoices_query.filter(ReceiptInvoice.receipt_company_cnpj == receipt_invoice_company_cnpj)

        # Filtra pelo status (todas não precisa de filtro)
        today_int = int(datetime.now().strftime("%Y%m%d"))
        if receipt_invoice_status == "aberta":
            invoices_query = invoices_query.filter(ReceiptInvoice.receipt_paid_date == None)
        elif receipt_invoice_status == "fechada":
            invoices_query = invoices_query.filter(ReceiptInvoice.receipt_paid_date != None)
        elif receipt_invoice_status == "atrasada":
            invoices_query = invoices_query.filter(
                ReceiptInvoice.receipt_paid_date == None,
                ReceiptInvoice.receipt_payment_date < today_int
            )
            
        # Executa query
        invoices = invoices_query.all()

        if not invoices:
            msg = "Fatura de recebimento não encontrada!"
            logger.warning(msg)
            return {"message": msg}, 404
        

        result = []
        
        # define status de cada fatura (atrasada, aberta, fechada)
        for inv in invoices:
            if inv.receipt_paid_date is not None:
                status = "fechada"
            elif inv.receipt_payment_date < today_int:
                status = "atrasada"
            else:
                status = "aberta"

            date_str = str(inv.receipt_payment_date)  # "20251210"
            date_str = f"{date_str[6:8]}/{date_str[4:6]}/{date_str[0:4]}"

            result.append({
                "ReceiptInvoiceNumber": inv.receipt_invoice_number,
                "ReceiptInvoiceCompanyCNPJ": inv.receipt_company_cnpj,
                "ReceiptValue": inv.receipt_value,
                "ReceiptInvoiceReceiptDate": date_str,
                "ReceiptInvoiceStatus": status
            })

        return {"receipt_invoices": result}, 200

    # deleta uma fatura a partir do par número e cnpj
    @app.delete('/deleteReceiptInvoice', tags=[receipt_invoice_tag],
                responses={"200": SuccessSchema, "404": ErrorSchema})
    def delete_receipt_invoice(query: ReceiptInvoiceSearchDelSchema):
        """Deleta uma fatura de recebimento"""

        invoice_number = query.ReceiptInvoiceNumber
        company_cnpj = query.ReceiptInvoiceCompanyCNPJ

        logger.debug(f"Deletando fatura {invoice_number} do CNPJ {company_cnpj}")

        session = Session()

        try:
            invoice = session.query(ReceiptInvoice).filter(
                ReceiptInvoice.receipt_invoice_number == invoice_number,
                ReceiptInvoice.receipt_company_cnpj == company_cnpj
            ).first()

            if not invoice:
                msg = f"Fatura {invoice_number} do CNPJ {company_cnpj} não encontrada!"
                logger.warning(msg)
                return {"message": msg}, 404

            session.delete(invoice)
            session.commit()

            return {"message": "Fatura de recebimento removida com sucesso!"}, 200

        except Exception as e:
            session.rollback()
            logger.error(f"Erro ao deletar fatura: {str(e)}")
            return {"message": "Erro ao deletar fatura"}, 500

        finally:
            session.close()

    # da uma fatura como paga a partir do par número e cnpj
    @app.patch('/markReceiptInvoicePaid', tags=[receipt_invoice_tag],
                responses={"200": SuccessSchema, "404": ErrorSchema})
    def mark_receipt_invoice_paid(query: ReceiptInvoiceUpdatePaidSchema):
        """Da uma fatura de recebimento como paga"""

        invoice_number = query.ReceiptInvoiceNumber
        company_cnpj = query.ReceiptInvoiceCompanyCNPJ

        logger.debug(f"Dando a fatura {invoice_number} do CNPJ {company_cnpj} como paga")

        session = Session()

        try:
            invoice = session.query(ReceiptInvoice).filter(
                ReceiptInvoice.receipt_invoice_number == invoice_number,
                ReceiptInvoice.receipt_company_cnpj == company_cnpj
            ).first()

            if not invoice:
                msg = f"Fatura {invoice_number} do CNPJ {company_cnpj} não encontrada!"
                logger.warning(msg)
                return {"message": msg}, 404
            
            if invoice.receipt_paid_date is not None:
                msg = f"Fatura {invoice_number} do CNPJ {company_cnpj} já foi dada como paga!"
                logger.warning(msg)
                return {"message": msg}, 409
                
            invoice.mark_as_paid()  # marca como paga usando a lógica do modelo
            session.commit()

            return {"message": "Fatura de recebimento dada como paga com sucesso!"}, 200

        except Exception as e:
            session.rollback()
            logger.error(f"Erro ao dar a fatura como paga: {str(e)}")
            return {"message": "Erro ao dar a fatura como paga"}, 500

        finally:
            session.close()

    return app


__all__ = ['configure_receipt_invoice_endpoints', 'receipt_invoice_tag']
