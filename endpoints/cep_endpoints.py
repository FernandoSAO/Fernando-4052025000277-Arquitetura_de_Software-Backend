from flask_openapi3 import Tag
from sqlalchemy.exc import IntegrityError
from logger import logger
from schemas import *
from utilities import date_utilities
import requests

# definindo tags
cep_tag = Tag(name="CEP", description="Busca de informção de residência na API dos Correios (ViaCEP) dado um CEP")

def configure_cep_endpoints(app):
    """
    Configura todas as rotas relacionadas ao CEP na aplicação Flask
    """

    @app.get('/getCEPInformation', tags=[cep_tag],
            responses={"200": CorreiosResponseSchema, "404": ErrorSchema})
    def consultar_cep(query: CEPBuscaSchema):
        """Faz a busca das informações de indereço na API dos Correios (ViaCEP)

        Retorna as informações da API ViaCEP.
        """

        print(f"CEP: {query.CEP}")
        cep = query.CEP

        logger.debug(f"Consultando CEP: {cep}")

        # Limpa o CEP (remove hífen, pontos, espaços)
        cep_limpo = ''.join(filter(str.isdigit, cep))

        # Valida se tem 8 dígitos
        if len(cep_limpo) != 8:
            logger.warning(f"CEP inválido (não tem 8 dígitos): {cep}")
            return {"message": "CEP deve conter 8 dígitos numéricos."}, 400

        try:
            # Monta a URL e faz a requisição para o ViaCEP
            url = f"https://viacep.com.br/ws/{cep_limpo}/json/"
            resposta = requests.get(url, timeout=10)

            # Verifica se a requisição foi bem-sucedida
            if resposta.status_code != 200:
                logger.error(f"Erro ao acessar ViaCEP. Status: {resposta.status_code}")
                return {"message": "Serviço de CEP indisponível no momento."}, 500
            
            dados = resposta.json()

            # Trata a resposta (ViaCEP retorna {"erro": true} para CEP não encontrado)
            if dados.get("erro"):
                logger.warning(f"CEP não encontrado: {cep}")
                return {"message": "CEP não encontrado."}, 404
            
            # Guarda os dados formatados
            resposta = CorreiosResponseSchema(
                CompanyStreetAddress=dados.get("logradouro"),
                CompanyNeighborhoodDistrict=dados.get("bairro"), 
                CompanyState=dados.get("uf"),
                erro=False
            )

            # Retorna os dados
            return resposta.dict(), 200

        except requests.exceptions.Timeout:
            logger.error("Timeout ao consultar o ViaCEP.")
            return {"message": "Tempo excedido ao consultar o serviço."}, 504
        except requests.exceptions.RequestException as e:
            logger.error(f"Erro de conexão ao consultar ViaCEP: {e}")
            return {"message": "Erro de conexão com o serviço de CEP."}, 500
        
    return app

# Exportação padrão para o __init__.py
__all__ = ['configure_cep_endpoints', 'cep_tag']