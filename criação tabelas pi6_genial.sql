CREATE SCHEMA IF NOT EXISTS ds;
SET search_path TO ds, public;

------------------------------------------------------------ TABELA DADOS PERFIL CLIENTE
CREATE TABLE IF NOT EXISTS ds.stg_cliente (
  cd_conta           text,
  id_cliente         text,
  dt_nasc            text,
  tp_pessoa          text,
  trader_declarado   text,		-- Indica se o cliente é trader ou não
  perfil_suitability text,		-- Indica o perfil de investimento do cliente
  sexo               text,
  estado_civil       text,
  cidade             text,
  uf                 text,
  profissao          text,
  valor_rendimentos  text,
  valor_patrimonio   text,
  _ingest_ts         timestamp default now()
);


------------------------------------------------------------ TABELA STATUS CLIENTE

CREATE TABLE IF NOT EXISTS ds.stg_status (
  id_conta                text,
  cd_conta                text,
  id_cliente              text,
  data_habilitacao        text,		-- Habilitação é a data em que o cliente abriu a conta
  data_ativacao           text,		-- Ativação é quando o cliente teve pela primeira vez + R$ 10,00 na conta
  valor_posicao           text,		-- Soma de todos os valores (saldo/investimentos) do cliente na Genial
  ultima_data_negociacao  text,		-- Data da ultima negociação de qualquer produto de investimento
  status                  text,		-- Status atual do clientes
  _ingest_ts              timestamp DEFAULT now()
);

------------------------------------------------------------ TABELA CAPTAÇÃO CLIENTE

CREATE TABLE IF NOT EXISTS ds.stg_captacao (
  id_conta        text,
  cd_conta        text,
  id_cliente      text,
  fluxo_captacao  text,   -- ex.: PIX, TED, DOC, BOLETO...
  tipo_captacao   text,   -- ex.: D (RESGATE) / C (APORTE)
  data_captacao   text,
  _ingest_ts      timestamp DEFAULT now()
);

------------------------------------------------------------ TABELA POSIÇÃO CLIENTE

CREATE TABLE IF NOT EXISTS ds.stg_posicao (
  id_conta     text,
  id_cliente   text,
  cd_conta     text,
  produto      text,	-- Nome do produto de investimento: CDB (RENDA FIXA), CSAN3 (RENDA VARIAVEL)...
  classe       text,	-- Classe de investimento ex: RENDA FIXA, TESOURO DIRETO, FUNDOS...
  subclasse    text,	-- Subcategoria das classes de investimento, ex: AÇÕES (FUNDOS), CDB LD (RENDA FIXA)...
  quantidade   text,
  valor        text,
  _ingest_ts   timestamp DEFAULT now()
);

----------------------------------------------------------------------------------------------------------------
---------   TIPAR TABELAS PORQUE TODOS OS CAMPOS ESTAVAM COMO TEXT PARA FACILITAR IMPORTAÇÃO   -----------------
----------------------------------------------------------------------------------------------------------------


CREATE TABLE IF NOT EXISTS ds.cliente(
  id_cliente         bigint,
  dt_nasc            date,
  tp_pessoa          char(1),
  trader_declarado   text,		-- Indica se o cliente é trader ou não
  perfil_suitability text,		-- Indica o perfil de investimento do cliente
  sexo               char(1),
  estado_civil       text,
  cidade             text,
  uf                 char(2),
  profissao          text,
  valor_rendimentos  numeric(18,2),
  valor_patrimonio   numeric(18,2),
  _ingest_ts         timestamp default now()
);

select count(*) from ds.cliente  --  2.012.027  linhas

INSERT INTO ds.cliente (
  id_cliente, dt_nasc, tp_pessoa, trader_declarado,
  perfil_suitability, sexo, estado_civil, cidade, uf, profissao,
  valor_rendimentos, valor_patrimonio, _ingest_ts
)
SELECT distinct ON(id_cliente)
  id_cliente::bigint * 2,     -- mascarando aqui
  dt_nasc::date,
  tp_pessoa,
  trader_declarado,
  perfil_suitability,
  sexo,
  estado_civil,
  cidade,
  uf,
  profissao,
  valor_rendimentos::numeric(18,2),
  valor_patrimonio::numeric(18,2),
  _ingest_ts
FROM ds.stg_cliente;

CREATE INDEX IF NOT EXISTS ix_clientes_id ON ds.cliente (id_cliente);     
DROP INDEX IF EXISTS ds.ix_clientes_id;

----------------------------------------------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS ds.status_cliente (
  id_conta                bigint,
  cd_conta                bigint,
  id_cliente              bigint,
  data_habilitacao        date,				-- Habilitação é a data em que o cliente abriu a conta
  data_ativacao           date,				-- Ativação é quando o cliente teve pela primeira vez + R$ 10,00 na conta
  valor_posicao           numeric(18,2),	-- Soma de todos os valores (saldo/investimentos) do cliente na Genial
  ultima_data_negociacao  date,				-- Data da ultima negociação de qualquer produto de investimento
  status                  text,				-- Status atual do cliente
  _ingest_ts              timestamp DEFAULT now()
);

select count(*) from ds.status  --  1.158.089  linhas

INSERT INTO ds.status_cliente (
  id_conta, cd_conta, id_cliente,
  data_habilitacao, data_ativacao, valor_posicao,
  ultima_data_negociacao, status, _ingest_ts
)
SELECT
  NULLIF(id_conta,'')::bigint *2,
  NULLIF(cd_conta,'')::bigint *2,
  NULLIF(id_cliente,'')::bigint *2,
  NULLIF(data_habilitacao,'')::date,
  NULLIF(data_ativacao,'')::date,
  CASE
    WHEN valor_posicao IS NULL OR btrim(valor_posicao) IN ('','null') THEN NULL
    ELSE REPLACE(valor_posicao, ',', '.')::numeric(18,2)
  END,
  NULLIF(ultima_data_negociacao,'')::date,
  NULLIF(status,''),
  _ingest_ts
FROM ds.stg_status;

CREATE INDEX IF NOT EXISTS ix_status_id_cliente ON ds.status_cliente (id_cliente);
CREATE INDEX IF NOT EXISTS ix_status_cd_conta   ON ds.status_cliente (cd_conta);
CREATE INDEX IF NOT EXISTS ix_status_status      ON ds.status_cliente (status);
CREATE INDEX IF NOT EXISTS ix_status_ultima_data ON ds.status_cliente (ultima_data_negociacao);

----------------------------------------------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS ds.captacao (
  id_conta        bigint,
  cd_conta        bigint,
  id_cliente      bigint,
  fluxo_captacao  text,);			-- ex.: PIX, TED, DOC, BOLETO...
  tipo_captacao   char(1),			-- ex.: D (RESGATE) / C (APORTE)
  data_captacao   date,
  _ingest_ts      timestamp DEFAULT now(),
  CONSTRAINT ck_captacao_tipo CHECK (tipo_captacao IN ('D','C'))
 
select count(*) from ds.captacao  --  1.416.834  linhas

INSERT INTO ds.captacao (
  id_conta, cd_conta, id_cliente, fluxo_captacao, tipo_captacao, data_captacao, _ingest_ts
)
SELECT
  NULLIF(id_conta,'')::bigint *2,
  NULLIF(cd_conta,'')::bigint *2,
  NULLIF(id_cliente,'')::bigint *2,
  NULLIF(fluxo_captacao,''),
  LEFT(NULLIF(tipo_captacao,''),1),
  NULLIF(data_captacao,'')::date,
  _ingest_ts
FROM ds.stg_captacao;

CREATE INDEX IF NOT EXISTS ix_captacao_id_cliente ON ds.captacao (id_cliente);
CREATE INDEX IF NOT EXISTS ix_captacao_cd_conta   ON ds.captacao (cd_conta);
CREATE INDEX IF NOT EXISTS ix_captacao_data       ON ds.captacao (data_captacao);
CREATE INDEX IF NOT EXISTS ix_captacao_tipo       ON ds.captacao (tipo_captacao);

----------------------------------------------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS ds.posicao (
  id_conta     bigint,
  id_cliente   bigint,
  cd_conta     bigint,
  produto      text,	-- Nome do produto de investimento: CDB (RENDA FIXA), CSAN3 (RENDA VARIAVEL)...
  classe       text,	-- Classe de investimento ex: RENDA FIXA, TESOURO DIRETO, FUNDOS...
  subclasse    text,	-- Subcategoria das classes de investimento, ex: AÇÕES (FUNDOS), CDB LD (RENDA FIXA)...
  quantidade   numeric(18,6),
  valor        numeric(18,2),
  _ingest_ts   timestamp DEFAULT now()
);

select count(*) from ds.posicao  --  195.952  linhas 

INSERT INTO ds.posicao (
  id_conta, id_cliente, cd_conta, produto, classe, subclasse, quantidade, valor, _ingest_ts
)
SELECT
  NULLIF(id_conta,'')::bigint *2,
  NULLIF(id_cliente,'')::bigint *2,
  NULLIF(cd_conta,'')::bigint *2,
  NULLIF(produto,''),
  NULLIF(classe,''),
  NULLIF(subclasse,''),
  CASE
    WHEN quantidade IS NULL OR btrim(quantidade) IN ('','null') THEN NULL
    ELSE REPLACE(quantidade, ',', '.')::numeric(18,6)
  END,
  CASE
    WHEN valor IS NULL OR btrim(valor) IN ('','null') THEN NULL
    ELSE REPLACE(valor, ',', '.')::numeric(18,2)
  END,
  _ingest_ts
FROM ds.stg_posicao;

CREATE INDEX IF NOT EXISTS ix_posicao_id_cliente ON ds.posicao (id_cliente);
CREATE INDEX IF NOT EXISTS ix_posicao_cd_conta   ON ds.posicao (cd_conta);
CREATE INDEX IF NOT EXISTS ix_posicao_classe     ON ds.posicao (classe, subclasse);

----------------------------------------------------------------------------------------------------------------

---- VERIFICANDO INTEGRIDADE ENTRE ID_CLIENTEs das tabelas

-- a) clientes: checar duplicados
SELECT id_cliente, COUNT(*) 
FROM ds.cliente
GROUP BY id_cliente 
HAVING COUNT(*) > 1;

-- b) filhos: checar linhas com id_cliente que não existe na mestre
SELECT 'status_cliente' AS tabela, COUNT(*) AS faltantes
FROM ds.status_cliente s
LEFT JOIN ds.cliente c USING (id_cliente)
WHERE c.id_cliente IS NULL
UNION ALL
SELECT 'captacao', COUNT(*) 
FROM ds.captacao a
LEFT JOIN ds.cliente c USING (id_cliente)
WHERE c.id_cliente IS NULL
UNION ALL
SELECT 'posicao', COUNT(*) 
FROM ds.posicao p
LEFT JOIN ds.cliente c USING (id_cliente)
WHERE c.id_cliente IS NULL;

----- DELETANDO ID_CLIENTE que NÃO CONSTAM na tabela de perfil de CLIENTE
DELETE FROM ds.status_cliente
WHERE id_cliente NOT IN (SELECT id_cliente FROM ds.cliente);

DELETE FROM ds.captacao
WHERE id_cliente NOT IN (SELECT id_cliente FROM ds.cliente);

DELETE FROM ds.posicao
WHERE id_cliente NOT IN (SELECT id_cliente FROM ds.cliente);

SELECT DISTINCT id_cliente
FROM ds.status_cliente
WHERE id_cliente NOT IN (SELECT id_cliente FROM ds.cliente);

select count(*) from ds.cliente  --  2.012.027  linhas
select count(*) from ds.status  --  1.158.089  linhas
select count(*) from ds.captacao  --  1.416.834  linhas
select count(*) from ds.posicao  --  195.952  linhas
