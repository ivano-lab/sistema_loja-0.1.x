"""from .produto import Produto
from .cliente import Cliente
from .venda import Venda
from .utils import *

__all__ = ['utils', 'produto', 'venda', 'cliente', 'relatorio']
"""
from .utils import get_connection
from .produto import Produto
from .cliente import Cliente
from .venda import Venda
from .utils import *  # mantém as funções auxiliares expostas

__all__ = [
    'get_connection',
    'Produto',
    'Cliente',
    'Venda'
]
