"""Funções usadas por mais de uma página."""

from pathlib import Path

import pandas as pd
import streamlit as st

RAIZ = Path(__file__).resolve().parent


@st.cache_data
def carregar(nome):
    return pd.read_parquet(RAIZ / f"data/processed/{nome}.parquet")


def numero(valor, casas=0):
    """Formata no padrão brasileiro: 1234.5 vira 1.234,5 (com uma casa)."""
    return f"{valor:,.{casas}f}".translate(str.maketrans(",.", ".,"))
