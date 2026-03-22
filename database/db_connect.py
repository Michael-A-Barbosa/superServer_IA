import fdb
import json
import os
from enum import Enum

config_clientes = None

class TipoDB(Enum):
    GERENCIAL = 'GERENCIAL'
    FISCAL    = 'FISCAL'
    XML       = 'XML'

def load():
    global config_clientes
    try:
        # Padrão original via Serviço nbSuperServ
        # config_path = os.environ.get('SUPERSERVICE_CONFIGPATH')
        
        # SOBREPOSIÇÃO BRUTA: Caminho das configs que serão atualizadas "agora":
        config_path = r'C:\conf\conf'
        
        if not config_path:
            raise Exception("Nenhum caminho de configuração de banco definido.")
            
        with open(config_path, "r", encoding='utf-8-sig') as file:
            config_clientes = json.loads(file.read())
    except Exception as e:
        print(f"Erro ao carregar configurações: {e}")
        config_clientes = {}

def get_all_clients():
    """Retorna o dicionário de todos os tokens/clientes."""
    global config_clientes
    if not config_clientes:
        load()
    return config_clientes

def get_connection(token, db_type):
    """
    Retorna a conexão com o banco para um cliente (token) específico e um ambiente.
    """
    global config_clientes
    if not config_clientes:
        load()

    conf = config_clientes.get(token)
    if not conf:
        raise Exception(f"Token '{token}' não encontrado nas configurações.")

    dbPath_map = {
        'GERENCIAL': 'Database',
        'FISCAL': 'Database_Fiscal',
        'XML': 'Database_XML'
    }
    
    dbPath = dbPath_map.get(str(db_type).upper())
    if not dbPath:
        raise Exception(f"Tipo de banco '{db_type}' inválido. Use GERENCIAL, FISCAL ou XML.")

    if dbPath not in conf:
        raise Exception(f"Banco de dados '{dbPath}' não configurado para o token '{token}'!")
    
    db = fdb.connect(
        dsn=conf[dbPath],
        user=conf.get("User_Name", "SYSDBA"), 
        password=conf.get("Password", "masterkey"),
        charset="utf8"
    )
    
    return db

load()
