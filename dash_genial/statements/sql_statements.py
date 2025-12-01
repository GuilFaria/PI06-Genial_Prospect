import psycopg2
import os
import pandas as pd

from psycopg2 import Error
from dotenv import load_dotenv
from typing import AnyStr, Dict, Tuple, Literal


def get_db_config() -> Dict[AnyStr, AnyStr]:
    '''
    Retorna dicionário contendo os valores de configuração para conexão com banco de dados. Segue algumas tratativas para cada tipo de erro encontrado:
    - Caso tenha uma EnviromentError Exception -> Ajuste o arquivo .env de acordo com as credenciais da instância;
    '''
    
    try:
        load_dotenv()

        dict_config = {
            "host": os.getenv("HOST_DATABASE"),
            "database": os.getenv("NAME_DATABASE"),
            "user": os.getenv("USERNAME_DATABASE"),
            "password": os.getenv("USER_PASSWORD_DATABASE"),
            "port": os.getenv("PORT_DATABASE")
        }
    except Exception:
        raise EnvironmentError('Não foi possível encontrar as váriaveis de ambiente.')

    return dict_config

#/----------Connection Function----------\
def fn_connection_dw():
    '''
    Realiza a conexão direta com o Data Warehouse Postgres e retorna o objeto da conexão.
    Agora, segue algumas tratativas para possiveis erros a seguir:
    - Caso tenha uma RuntimeError Exception -> Ajuste os valores do .env e faça teste manual para entender o porque não conectou;
    - Caso tenha uma Exception comum -> Verifique o acontecido de forma geral.
    '''

    try:
        dict_config_db = get_db_config()

        conn = psycopg2.connect(**dict_config_db)

    except Error:
        raise RuntimeError(f'Erro na conexão com o banco de dados.')
    
    except Exception as e:
        raise ValueError(f'Houve algum erro - {e}')
    
    return conn



#/----------Query Functions----------\
def fn_consult_values(table: str, schema: str | None = None, conn=None):
    '''Realiza consulta no DW e devolve um dataframe.'''

    if not conn:
        conn = fn_connection_dw()
    
    query = f'SELECT * FROM {schema+"." if schema else ""}{table}'

    with conn.cursor() as cursor:
        cursor.execute(query)
        data = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]

    return pd.DataFrame(data, columns=columns)