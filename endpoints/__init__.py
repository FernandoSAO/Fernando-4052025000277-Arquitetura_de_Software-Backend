"""
Exporta todos os endpoints do sistema para facilitar o import no app.py
"""

from .company_endpoints import configure_company_endpoints
from .receipt_invoice_endpoints import configure_receipt_invoice_endpoints
from .payment_invoice_endpoints import configure_payment_invoice_endpoints
from .cep_endpoints import configure_cep_endpoints

# Lista de todos os configuradores disponíveis
__all__ = [
    'configure_company_endpoints',
    'configure_receipt_invoice_endpoints',
    'configure_payment_invoice_endpoints',
    'configure_cep_endpoints',
    'configure_all_endpoints'  
]

# Função que configura TODOS os endpoints de uma vez
def configure_all_endpoints(app):
    """
    Configura todos os endpoints na aplicação Flask
    """
    app = configure_company_endpoints(app)  
    app = configure_receipt_invoice_endpoints(app)
    app = configure_payment_invoice_endpoints(app)
    app = configure_cep_endpoints(app)
    
    return app