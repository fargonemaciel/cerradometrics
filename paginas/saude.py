import altair as alt
import streamlit as st

from comum import carregar, numero

FONTES = "https://github.com/fargonemaciel/cerradometrics/blob/main/data/FONTES.md"


def grafico_de_barras(dados, valor, rotulo, dica, ordem, destaque):
    """Barras horizontais com o valor escrito na ponta e uma região em destaque."""
    base = alt.Chart(dados).encode(
        y=alt.Y("nome:N", sort=ordem, title=None, axis=alt.Axis(labelLimit=260, ticks=False, domain=False)),
        x=alt.X(f"{valor}:Q", axis=None, scale=alt.Scale(domain=[0, dados[valor].max() * 1.3])),
        tooltip=[alt.Tooltip("nome:N", title="Região"), alt.Tooltip(f"{rotulo}:N", title=dica)],
    )
    cor = alt.condition(
        alt.datum.regiao == destaque,
        alt.value(st.get_option("theme.primaryColor")),
        alt.value(st.get_option("theme.textColor")),
    )
    opacidade = alt.condition(alt.datum.regiao == destaque, alt.value(1), alt.value(0.3))
    barras = base.mark_bar().encode(color=cor, opacity=opacidade)
    textos = base.mark_text(align="left", dx=6, fontSize=14, color=st.get_option("theme.textColor"))
    return (barras + textos.encode(text=f"{rotulo}:N")).properties(height=alt.Step(40))


regioes = carregar("oferta_regioes").set_index("regiao")
equipes_mes = carregar("oferta_equipes_mes")
ras = carregar("ras_regioes")

por_mes = equipes_mes.pivot(index="mes", columns="regiao", values="equipes")
regioes["equipes_inicio"], regioes["equipes_fim"] = por_mes.iloc[0], por_mes.iloc[-1]
regioes["novas"] = regioes["equipes_fim"] - regioes["equipes_inicio"]
regioes["crescimento"] = 100 * regioes["novas"] / regioes["equipes_inicio"]

# No gráfico, cada região aparece com a sua RA mais populosa, para ser reconhecida.
ra_mais_populosa = {
    "Central": "Plano Piloto",
    "Centro-Sul": "Guará",
    "Leste": "São Sebastião",
    "Norte": "Planaltina",
    "Oeste": "Ceilândia",
    "Sudoeste": "Samambaia",
    "Sul": "Gama",
}
regioes["nome"] = [f"{regiao} ({ra_mais_populosa[regiao]})" for regiao in regioes.index]
regioes["rotulo_carga"] = regioes["sem_plano_por_equipe"].map(numero)
regioes["rotulo_crescimento"] = [
    f"+{novas} ({numero(pct, 1)}%)" for novas, pct in zip(regioes["novas"], regioes["crescimento"])
]
regioes = regioes.sort_values("sem_plano_por_equipe", ascending=False)

media_df = regioes["sem_plano"].sum() / regioes["equipes"].sum()
oeste, central = regioes.loc["Oeste"], regioes.loc["Central"]

st.title("Onde você mora no DF muda a saúde que você recebe?")

st.markdown(
    f"#### Na região de Ceilândia, cada equipe de saúde tem cerca de "
    f"{numero(round(oeste['sem_plano_por_equipe'], -2))} moradores sem plano; "
    f"na do Plano Piloto, cerca de {numero(round(central['sem_plano_por_equipe'], -2))}."
)
st.markdown(
    "Aqui, **equipe** é a de Saúde da Família: médico, enfermeiro, técnico e agentes "
    "comunitários que cuidam dos moradores de um território a partir da UBS, o posto de "
    "saúde do bairro. Quem não tem plano tende a depender mais dela."
)

st.subheader("Como é onde você mora?")
ra = st.selectbox(
    "Escolha sua região administrativa",
    ras["ra"],
    index=None,
    placeholder="Ex.: Samambaia",
    key="saude_ra",
)
destaque = "Oeste"
if ra:
    destaque = ras.set_index("ra").loc[ra, "regiao"]
    sua = regioes.loc[destaque]
    diferenca = 100 * (sua["sem_plano_por_equipe"] / media_df - 1)
    vizinhas = ", ".join(ras.loc[ras["regiao"] == destaque, "ra"])
    st.info(
        f"Cada equipe tem **{numero(sua['sem_plano_por_equipe'])} moradores sem plano**, "
        f"{numero(abs(diferenca))}% {'acima' if diferenca > 0 else 'abaixo'} da média do DF. "
        f"Desde dezembro de 2020, a região ganhou **{sua['novas']} equipes**.\n\n"
        f"O número vale para a região de saúde inteira, e não só para a sua RA. "
        f"Ela reúne: {vizinhas}.",
        title=f"{ra} fica na região de saúde {destaque}",
        icon=":material/location_on:",
    )

st.subheader("Os grandes números")
st.markdown("Os três primeiros são moradores sem plano para cada equipe, em 2024.")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Região Oeste", numero(oeste["sem_plano_por_equipe"]), help="Ceilândia, Sol Nascente/Pôr do Sol e Brazlândia")
col2.metric("Região Central", numero(central["sem_plano_por_equipe"]), help="Plano Piloto, Lago Sul, Lago Norte, Cruzeiro, Sudoeste/Octogonal e Varjão")
col3.metric("Média do DF", numero(media_df))
col4.metric(
    "Equipes no DF",
    numero(regioes["equipes_fim"].sum()),
    help=f"Em outubro de 2026. Eram {numero(regioes['equipes_inicio'].sum())} em dezembro de 2020.",
)

st.subheader("A região de Ceilândia tem a maior carga de moradores sem plano por equipe")
st.altair_chart(
    grafico_de_barras(
        regioes.reset_index(),
        "sem_plano_por_equipe",
        "rotulo_carga",
        "Moradores sem plano por equipe",
        regioes["nome"].tolist(),
        destaque,
    ),
    alt="Moradores sem plano por equipe em cada região de saúde: maior na Oeste, menor na Central",
)
st.caption(
    "Equipes em dezembro de 2024 e população urbana de 2024. Entre parênteses, a região "
    "administrativa mais populosa de cada região de saúde."
)
st.markdown(
    "Contando **todos** os moradores, a Central teria a maior carga, mas lá 3 em cada 4 têm "
    "plano de saúde. Na Oeste, são cerca de 2 em cada 10."
)

st.subheader("Todas as regiões ganharam equipes, mas o crescimento não acompanhou a carga")
st.altair_chart(
    grafico_de_barras(
        regioes.reset_index(),
        "crescimento",
        "rotulo_crescimento",
        "Equipes a mais",
        regioes["nome"].tolist(),
        destaque,
    ),
    alt="Crescimento do número de equipes por região desde 2020: maior na Central, menor na Sudoeste",
)
st.caption(
    "Equipes a mais entre dezembro de 2020 e outubro de 2026. As regiões estão na mesma ordem "
    "do gráfico anterior, da maior para a menor carga."
)
st.markdown(
    f"O DF passou de {numero(regioes['equipes_inicio'].sum())} para "
    f"{numero(regioes['equipes_fim'].sum())} equipes. A Central, com a menor carga, teve o maior "
    "crescimento percentual, mas partiu de uma base pequena: poucas equipes a mais já pesam muito."
)

st.subheader("O que isso não diz")
st.markdown("""
- **Não mede atendimento.** Não sabemos se há vaga, quanto se espera ou se a equipe está completa.
- **Não ter plano não é o mesmo que usar o SUS.** Quem tem plano também usa a rede pública.
- **Não explica o porquê.** Os números mostram onde as equipes estão, e não o motivo.
- **Não prova que melhorou para o morador.** Há mais equipes, mas a população também mudou.
- **Não separa regiões parecidas.** A ordem entre Sudoeste e Leste muda conforme a fonte de
  população, e Sul e Norte estão próximas demais. As pontas, Oeste e Central, não mudam.
- **Não conta a população rural.** A pesquisa não informa em qual região ela mora. Refeita com
  o Censo 2022, que inclui a área rural, a conta mantém Oeste e Central nas pontas.
- **Não mostra quem vem de fora.** A Central atende também gente que trabalha lá e mora em
  outra região.
""")

st.subheader("Metodologia e fontes")
with st.expander("Como a conta foi feita"):
    st.markdown("""
1. **Equipes:** contamos as equipes de Saúde da Família ativas no Cadastro Nacional de
   Estabelecimentos de Saúde (CNES). O total de dezembro de 2024, 639, é igual ao oficial.
2. **Região:** usamos as 7 regiões de saúde da Secretaria de Saúde. Corrigimos a região de
   algumas UBS que estavam sem essa informação ou em desacordo com a lista oficial.
3. **População sem plano:** vem da Pesquisa Distrital por Amostra de Domicílios (PDAD) de
   2024. Quem respondeu "não sabe" fica fora do percentual, como nos relatórios oficiais.
4. **Conta:** moradores sem plano ÷ equipes.
5. **Margem de erro:** a pesquisa ouve uma amostra. Sorteamos os domicílios de novo mil vezes,
   e Oeste e Central ficaram nas pontas em todas.
6. **Começo em 2020:** em maio daquele ano o cadastro trocou os códigos das equipes, e os
   números anteriores não são comparáveis.
""")
    margem = regioes[["nome", "rotulo_carga"]].rename(columns={"nome": "Região", "rotulo_carga": "Sem plano por equipe"})
    margem["Margem de erro (95%)"] = [
        f"{numero(de)} a {numero(ate)}" for de, ate in zip(regioes["sem_plano_de"], regioes["sem_plano_ate"])
    ]
    st.table(margem.set_index("Região"), alt="Moradores sem plano por equipe e margem de erro em cada região")

st.markdown(f"""
- **CNES**, Ministério da Saúde/DATASUS: [cnes.datasus.gov.br](https://cnes.datasus.gov.br)
- **PDAD Ampliada 2024**, IPEDF: [pdad.ipe.df.gov.br](https://pdad.ipe.df.gov.br)
- **Dado bruto:** [links diretos de cada arquivo usado]({FONTES})
""")
st.caption("Dados baixados em 18/12/2026.")
