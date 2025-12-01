import streamlit as st

st.write('O projeto foi desenvolvido com o intuito de...')
st.markdown("""
Este dashboard foi desenvolvido para consolidar dados de **clientes, captação e posição**
com base nas tabelas `ds.cliente`, `ds.status_cliente`, `ds.captacao` e `ds.posicao`.

**Tecnologias utilizadas:**
- Streamlit
- PostgreSQL (AWS RDS)
- SQLAlchemy + python-dotenv
- Plotly para visualizações
""")