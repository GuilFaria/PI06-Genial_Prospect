import streamlit as st


st.set_page_config(page_title= 'Dash - Genial Prospect', page_icon= 'https://logosandtypes.com/wp-content/uploads/2022/07/genial-investimentos.svg', initial_sidebar_state= 'expanded')

st.logo('https://lp1.genialinvestimentos.com.br/convocacao-selecao-genial/img/Genial-Investimentos-neg.png', size= 'large')

pg = st.navigation({
    "Dashboard": [st.Page(r'.\pages\dashboard_pages\pagina_inicial.py', title= 'Página Inicial', icon= ':material/home:')],
    "Guia": [st.Page(r'.\pages\guide_pages\sobre_projeto.py', title= 'Sobre o Projeto', icon= ':material/info:')]
    }
)

pg.run()