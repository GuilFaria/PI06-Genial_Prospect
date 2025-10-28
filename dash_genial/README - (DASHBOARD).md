# Dash - Genial Prospect (Guia)
Aqui você  encontrará o passo-a-passo para desenvolver melhorias no Dashboard (DataViz) construido para o projeto **Genial Prospect**.

## Quick-start

Para iniciar, clone o repositório em uma pasta local com o código:
```
git clone -https://github.com/GuilFaria/PI06-Genial_Prospect
```

Depois, faça a instalação das seguintes bibliotecas python em seu ambiente usando o prompt de comando:

```
py -m pip install streamlit
py -m pip install pandas
py -m pip install psycopg2 #NOVA LIB
py -m pip install python-dotenv #NOVA LIB
```

após isso, basta iniciar (no mesmo prompt), o repositório onde ficam os códigos do Dashboard, dessa forma:

```
cd dash_genial #(supondo que esteja no repositório fonte)
py -m streamlit run main.py
```

## Observações Importantes

#### Arquivo de Variáveis de Ambiente (.env)
O arquivo .env é um arquivo secreto e PRECISA ser inserido na pasta raiz do repositório contendo as seguintes informações do banco de dados, APIs e etc.

Para acrescenta-lo, deve-se fazer os seguintes passos:

    1- Na pasta raiz (./dash_genial), crie um arquivo com o seguinte nome: **.env**;
    2- No arquivo .env criado, adicione as seguintes váriaveis: **HOST_DATABASE, NAME_DATABASE, USERNAME_DATABASE, USER_PASSWORD_DATABASE e PORT_DATABASE**, acresce na frente um igual ("=") e coloque em extenso os valores correspondente a cada variável (ex: **HOST_DATABASE = xpto.numeroseletras.us-east-2.rds.amazonaws.com**).

Coloque todas as variáveis apresentadas acima (tópico 2) e, após isso, funcionará normalmente.
Caso haja algum erro de conexão, verifique se as credenciais estão corretas, salve as atualizações do arquivo .env e tente novamente.