"""Gera os Parquet da página Saúde (camada de oferta).

Rodar a partir da raiz do projeto: python processamento/oferta.py
O raciocínio de cada passo está em notebooks/analise.ipynb, e a origem dos
arquivos, em data/FONTES.md.
"""

from pathlib import Path

import numpy as np
import pandas as pd
from leitor_dbc import ler_dbc

RAIZ = Path(__file__).resolve().parent.parent
BRUTOS = RAIZ / "data/raw"
SAIDA = RAIZ / "data/processed"

MES_REFERENCIA = "2412"
PRIMEIRO_MES = "2012"  # dez/2020: antes disso, o CNES usava outros códigos de equipe
EQUIPE_SAUDE_DA_FAMILIA = "70"
UF_DISTRITO_FEDERAL = 53
TEM_PLANO, NAO_TEM_PLANO = 1, 2

REGIAO_DO_CODIGO = {
    "1": "Centro-Sul",
    "2": "Central",
    "3": "Sul",
    "4": "Sudoeste",
    "5": "Oeste",
    "6": "Norte",
    "7": "Leste",
}

# UBS sem região no CNES ou em desacordo com a lista da Secretaria de Saúde.
UBS_CORRIGIDAS = {
    "Central": ["0011150", "4431618"],
    "Centro-Sul": ["9263632"],
    "Sul": ["2779331", "0010847", "2779404", "4979656", "4979699", "5789494", "8192650"],
    "Sudoeste": ["9480587", "9543945", "9647597"],
    "Oeste": ["9548203", "9571280", "9643338"],
    "Norte": ["0161616"],
    "Leste": ["0736260", "6268269", "9572481", "9572511", "8554277"],
}
REGIAO_DA_UBS = {ubs: regiao for regiao, lista in UBS_CORRIGIDAS.items() for ubs in lista}

# Código da RA na PDAD, nome e região de saúde (lista da SES-DF de 2024).
RAS = pd.DataFrame(
    [
        (5301, "Plano Piloto", "Central"),
        (5302, "Gama", "Sul"),
        (5303, "Taguatinga", "Sudoeste"),
        (5304, "Brazlândia", "Oeste"),
        (5305, "Sobradinho", "Norte"),
        (5306, "Planaltina", "Norte"),
        (5307, "Paranoá", "Leste"),
        (5308, "Núcleo Bandeirante", "Centro-Sul"),
        (5309, "Ceilândia", "Oeste"),
        (5310, "Guará", "Centro-Sul"),
        (5311, "Cruzeiro", "Central"),
        (5312, "Samambaia", "Sudoeste"),
        (5313, "Santa Maria", "Sul"),
        (5314, "São Sebastião", "Leste"),
        (5315, "Recanto das Emas", "Sudoeste"),
        (5316, "Lago Sul", "Central"),
        (5317, "Riacho Fundo", "Centro-Sul"),
        (5318, "Lago Norte", "Central"),
        (5319, "Candangolândia", "Centro-Sul"),
        (5320, "Águas Claras", "Sudoeste"),
        (5321, "Riacho Fundo II", "Centro-Sul"),
        (5322, "Sudoeste/Octogonal", "Central"),
        (5323, "Varjão", "Central"),
        (5324, "Park Way", "Centro-Sul"),
        (5325, "SCIA/Estrutural", "Centro-Sul"),
        (5326, "Sobradinho II", "Norte"),
        (5327, "Jardim Botânico", "Leste"),
        (5328, "Itapoã", "Leste"),
        (5329, "SIA", "Centro-Sul"),
        (5330, "Vicente Pires", "Sudoeste"),
        (5331, "Fercal", "Norte"),
        (5332, "Sol Nascente/Pôr do Sol", "Oeste"),
        (5333, "Arniqueira", "Sudoeste"),
        (5334, "Arapoanga", "Norte"),
        (5335, "Água Quente", "Sudoeste"),
    ],
    columns=["codigo", "ra", "regiao"],
)


def sem_acentos(nomes):
    """Permite a ordem alfabética do português, com Á junto de A."""
    return nomes.str.normalize("NFD").str.encode("ascii", "ignore").str.decode("ascii")


def contar_equipes(arquivo):
    """Conta as equipes de Saúde da Família ativas em cada região de saúde."""
    equipes = ler_dbc(arquivo, ["CNES", "TIPO_EQP", "TP_DESAT", "REGSAUDE"])
    ativas = equipes[(equipes["TIPO_EQP"] == EQUIPE_SAUDE_DA_FAMILIA) & (equipes["TP_DESAT"] == "0")]
    do_cadastro = ativas["REGSAUDE"].str.lstrip("0").map(REGIAO_DO_CODIGO)
    regiao = ativas["CNES"].map(REGIAO_DA_UBS).fillna(do_cadastro)
    if regiao.isna().any():
        sem_regiao = sorted(ativas.loc[regiao.isna(), "CNES"].unique())
        raise ValueError(f"{arquivo.name}: UBS sem região de saúde: {sem_regiao}")
    return regiao.value_counts()


def montar_serie():
    """Equipes por mês e região, no formato longo."""
    arquivos = sorted((BRUTOS / "cnes").glob("EPDF*.dbc"))
    meses = {a.stem[4:]: contar_equipes(a) for a in arquivos if a.stem[4:] >= PRIMEIRO_MES}
    serie = pd.DataFrame(meses).rename_axis("regiao").reset_index()
    serie = serie.melt(id_vars="regiao", var_name="mes", value_name="equipes")
    serie["mes"] = pd.to_datetime("20" + serie["mes"], format="%Y%m")
    return serie


def ler_moradores():
    moradores = pd.read_csv(
        BRUTOS / "pdad2024/microdados/moradores.zip",
        sep=";",
        decimal=",",
        encoding="utf-8-sig",
        usecols=["A01nficha", "A01uf", "localidade", "G05", "peso_mor"],
    )
    moradores = moradores[moradores["A01uf"] == UF_DISTRITO_FEDERAL]
    # O merge deixa de fora a área rural, que a pesquisa não separa por RA.
    return moradores.merge(RAS, left_on="localidade", right_on="codigo", validate="many_to_one")


def simular_sem_plano(moradores, vezes=1000):
    """Sorteia os domicílios de novo, dentro de cada RA, para medir a margem de erro."""
    sorteio = np.random.default_rng(2024)
    simulado = {}
    for ra, grupo in moradores.groupby("localidade"):
        validos = grupo[grupo["G05"].isin([TEM_PLANO, NAO_TEM_PLANO])]
        sem_plano = validos["peso_mor"].where(validos["G05"] == NAO_TEM_PLANO, 0)
        casas = validos.assign(sem_plano=sem_plano).groupby("A01nficha")[["sem_plano", "peso_mor"]].sum()
        casas = casas.to_numpy()
        somas = casas[sorteio.integers(len(casas), size=(vezes, len(casas)))].sum(axis=1)
        simulado[ra] = somas[:, 0] / somas[:, 1] * grupo["peso_mor"].sum()
    regiao_da_ra = RAS.set_index("codigo")["regiao"]
    return pd.DataFrame(simulado).T.groupby(regiao_da_ra).sum().T


def montar_regioes(moradores):
    """Uma linha por região de saúde, com população, equipes e carga por equipe."""
    validos = moradores[moradores["G05"].isin([TEM_PLANO, NAO_TEM_PLANO])]
    por_ra = moradores.groupby(["regiao", "localidade"])["peso_mor"].sum().to_frame("moradores")
    sem_plano = validos[validos["G05"] == NAO_TEM_PLANO].groupby(["regiao", "localidade"])["peso_mor"].sum()
    total_valido = validos.groupby(["regiao", "localidade"])["peso_mor"].sum()
    por_ra["sem_plano"] = sem_plano / total_valido * por_ra["moradores"]

    regioes = por_ra.groupby("regiao").sum()
    regioes["equipes"] = contar_equipes(BRUTOS / f"cnes/EPDF{MES_REFERENCIA}.dbc")
    regioes["moradores_por_equipe"] = regioes["moradores"] / regioes["equipes"]
    regioes["sem_plano_por_equipe"] = regioes["sem_plano"] / regioes["equipes"]
    simulado = simular_sem_plano(moradores) / regioes["equipes"]
    regioes["sem_plano_de"] = simulado.quantile(0.025)
    regioes["sem_plano_ate"] = simulado.quantile(0.975)
    return regioes.reset_index()


def main():
    SAIDA.mkdir(parents=True, exist_ok=True)
    tabelas = {
        "oferta_regioes": montar_regioes(ler_moradores()),
        "oferta_equipes_mes": montar_serie(),
        "ras_regioes": RAS[["ra", "regiao"]].sort_values("ra", key=sem_acentos),
    }
    for nome, tabela in tabelas.items():
        if tabela.isna().any().any():
            raise ValueError(f"{nome}: há valores vazios")
        destino = SAIDA / f"{nome}.parquet"
        tabela.to_parquet(destino, index=False)
        print(f"{destino.relative_to(RAIZ)}: {len(tabela)} linhas")


if __name__ == "__main__":
    main()
