from flask_openapi3 import Tag
from sqlalchemy.exc import IntegrityError
from model import Session, Company, PaymentInvoice, ReceiptInvoice
from logger import logger
from schemas import *
from utilities import date_utilities
from urllib.parse import unquote

# definindo a tag
company_tag = Tag(name="Empresa", description="Adição, visualização e remoção de empresas à base")

def configure_company_endpoints(app):
    """
    Configura todas as rotas relacionadas a empresas na aplicação Flask
    """

    # --- tags relacionadas a empresa ---

    @app.post('/addCompany', tags=[company_tag],
            responses={"200": SuccessSchema, "409": ErrorSchema, "400": ErrorSchema})
    def add_company(form: CompanyInsertSchema):
        """Adiciona uma nova empresa à base de dados

        Retorna uma representação da empresa
        """

        print(f"CNPJ: {form.CompanyCNPJ}")
        print(f"Razão Social: {form.CompanyCorporateName}")
        print(f"Nome Fantasia: {form.CompanyTradeName}")
        print(f"CEP: {form.CompanyCEP}")
        print(f"Logradouro: {form.CompanyStreetAddress}")
        print(f"Bairro/Distrito: {form.CompanyNeighborhoodDistrict}")
        print(f"UF: {form.CompanyState}")
        print(f"Complemento: {form.CompanyAddressComplement}")
        print(f"Responsável: {form.CompanyResponsible}")
        print(f"E-mail: {form.CompanyEmail}")
        print(f"Telefone: {form.CompanyPhone}")

        company = Company(
            company_cnpj=form.CompanyCNPJ,
            company_corporate_name=form.CompanyCorporateName,
            company_trade_name=form.CompanyTradeName,
            company_cep=form.CompanyCEP,
            company_street_address=form.CompanyStreetAddress,
            company_neighborhood_district=form.CompanyNeighborhoodDistrict,
            company_state=form.CompanyState,
            company_address_complement=form.CompanyAddressComplement,
            company_responsible=form.CompanyResponsible,
            company_email=form.CompanyEmail,
            company_phone=form.CompanyPhone
            )
        
        logger.debug(f"Adicionando empresa de nome: '{company.company_corporate_name}'")

        try:
            # criando conexão com a base
            session = Session()

            # verificar se cnpj já existe
            existing_cnpj = session.query(Company).filter(Company.company_cnpj == company.company_cnpj).first()

            if existing_cnpj:
                error_msg = f"CNPJ {form.CompanyCNPJ} já cadastrado!"
                logger.warning(error_msg)
                return {"message": error_msg}, 409
            
            # verificar se nome já existe
            existing_name = session.query(Company).filter(Company.company_corporate_name == company.company_corporate_name).first()

            if existing_name:
                error_msg = f"Nome {form.CompanyCorporateName} já cadastrado!"
                logger.warning(error_msg)
                return {"message": error_msg}, 409

            # adicionando empresa
            session.add(company)

            # efetivando o comando de adição de novo item na tabela
            session.commit()

            logger.debug(f"Adicionado empresa de nome: '{company.company_corporate_name}'")

            return {"message": "Empresa cadastrada com sucesso!"}, 200

        except Exception as e:
            # caso um erro fora do previsto
            error_msg = "Não foi possível salvar novo item :/"
            print(company.company_cnpj, company.company_corporate_name)
            logger.warning(f"Erro ao adicionar empresa '{company.company_corporate_name}', {error_msg}")
            return {"message": error_msg}, 400
        
    # listagem das faturas de pagamento como a opção de filtragem
    @app.get('/getCompaniesByFilters', tags=[company_tag],
             responses={"200": CompanySearchReturnListSchema, "404": ErrorSchema, "400": ErrorSchema})
    def get_companies_by_number(query: CompaniesSearchSchema):
        """Busca empresas com base no CNPJ , Nome Fantasia ou Razão Social. Caso todos vazios retorna todas as empresas"""

        company_cnpj = query.CompanyCNPJ
        company_trade_name = query.CompanyTradeName
        company_corporate_name = query.CompanyCorporateName

        logger.debug(f"Buscando empresas cnpj={company_cnpj}, nome fantasia={company_trade_name}, razão social={company_corporate_name}")

        # inicia sessão e query
        session = Session()
        company_query = session.query(Company)

        # Filtra pelo CNPJ se preenchido
        if company_cnpj:
            company_query = company_query.filter(Company.company_cnpj == company_cnpj)

        # Filtra pelo Nome Fantasia se preenchido
        if company_trade_name:
            company_query = company_query.filter(Company.company_trade_name == company_trade_name)

        # Filtra pela Razão Social se preenchido
        if company_corporate_name:
            company_query = company_query.filter(Company.company_corporate_name == company_corporate_name)
            
        # Executa query
        companies = company_query.all()

        if not companies:
            msg = "Empresa(s) não encontrada(s)!"
            logger.warning(msg)
            return {"message": msg}, 404
        
        number_invoices  = {}

        for company in companies:
            payment_count = session.query(PaymentInvoice).filter(PaymentInvoice.payment_company_cnpj == company.company_cnpj).count()
            receipt_count = session.query(ReceiptInvoice).filter(ReceiptInvoice.receipt_company_cnpj == company.company_cnpj).count()

            number_invoices[company.company_cnpj] = {
                "payment": payment_count,
                "receipt": receipt_count
            }

        return show_companies(companies, number_invoices), 200

    @app.delete('/deleteCompany', tags=[company_tag],
                responses={"200": SuccessSchema, "404": ErrorSchema})
    def del_company(query: CompanySearchDelSchema):
        """Deleta uma Empresa a partir do cnpj da empresa

        Retorna uma mensagem de confirmação da remoção.
        """
        company_cnpj = unquote(unquote(query.CompanyCNPJ))
        logger.debug(f"Deletando dados sobre a empresa #{company_cnpj}")
        # criando conexão com a base
        session = Session()

        try:

            # busca pelo cnpj no banco
            company = session.query(Company).filter(Company.company_cnpj == company_cnpj).first()

            if not company:
                error_msg = f"Empresa com CNPJ {company_cnpj} não encontrada!"
                logger.warning(error_msg)
                return {"message": error_msg, "CompanyCNPJ": company_cnpj}, 404
            
            # verifica se empresa tem faturas na base

            invoices_count = session.query(PaymentInvoice).filter(PaymentInvoice.payment_company_cnpj == company_cnpj).count()
            invoices_count += session.query(ReceiptInvoice).filter(ReceiptInvoice.receipt_company_cnpj == company_cnpj).count()

            if invoices_count > 0:
                error_msg = (f"Empresa com CNPJ {company_cnpj} com faturas na base de dados. " 
                    "Deletar as faturas primeiro para poder deletar a empresa.")
                logger.warning(error_msg)
                return {"message": error_msg, "CompanyCNPJ": company_cnpj}, 404

            company_name = company.company_corporate_name
            session.delete(company)
            session.commit()

            # retorna a representação da mensagem de confirmação
            logger.debug(f"Deletada empresa #{company.company_corporate_name}")
            return {"message": "Empresa removida com sucesso!"}, 200
        
        except Exception as e:
            session.rollback()
            error_msg = f"Erro ao deletar empresa: {str(e)}"
            logger.error(error_msg)
            return {"message": error_msg}, 500
        finally:
            session.close()

    return app

# Exportação padrão para o __init__.py
__all__ = ['configure_company_endpoints', 'company_tag']