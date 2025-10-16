import pandas as pd
import streamlit as st

from numpy.random import default_rng as rng

st.subheader('Genial Prospect', divider=True)

st.caption('_Uma visão sobre a prospecção e motor de I.A._')

df = pd.DataFrame(
    {
        "col1": list(range(20)) * 3,
        "col2": rng(0).standard_normal(60),
        "col3": ["a"] * 20 + ["b"] * 20 + ["c"] * 20,
    }
)

st.area_chart(df, x="col1", y="col2", color="col3")

st.button('Confirmar')