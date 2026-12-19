import streamlit as st

from comum import carregar, numero

st.image("assets/logo_escuro.png", alt="CerradoMetrics: dados para entender o DF", width="stretch")

st.title("O DF publica muitos dados. Aqui eles viram respostas.", text_alignment="center")
st.markdown(
    "O **CerradoMetrics** transforma dados públicos do Distrito Federal "
    "em respostas claras sobre a vida de quem mora aqui.",
    text_alignment="center",
)

with st.container(horizontal=True, horizontal_alignment="center"):
    if st.button("Ver a primeira resposta", type="primary", icon=":material/arrow_forward:", key="inicio_saude"):
        st.switch_page("paginas/saude.py")
    if st.button("Conheça o projeto", key="inicio_sobre"):
        st.switch_page("paginas/sobre.py")

st.space("medium")

carga = carregar("oferta_regioes").set_index("regiao")["sem_plano_por_equipe"].round(-2)

with st.container(border=True):
    imagem, texto = st.columns([2, 3], gap="medium", vertical_alignment="center")
    imagem.image("assets/passaro_terra.png", alt="", width="stretch")
    with texto:
        st.badge("Saúde · no ar", icon=":material/medical_services:", color="primary")
        st.subheader("Onde você mora no DF muda a saúde que você recebe?")
        st.markdown("Moradores sem plano de saúde para cada equipe de Saúde da Família, em 2024:")
        with st.container(horizontal=True):
            st.metric("Região de Ceilândia", f"~{numero(carga['Oeste'])}")
            st.metric("Região do Plano Piloto", f"~{numero(carga['Central'])}")

st.space("medium")
st.subheader("Como cada resposta é feita")

passos = [
    (":material/help:", "Uma pergunta", "Cada página responde a uma pergunta concreta sobre o DF."),
    (":material/verified:", "Fonte oficial", "Só dados públicos e abertos, com link para o dado bruto."),
    (":material/balance:", "Limites à vista", "Toda página explica também o que os dados não dizem."),
]
for coluna, (icone, titulo, descricao) in zip(st.columns(3), passos):
    coluna.markdown(f"#### {icone} {titulo}")
    coluna.markdown(descricao)

st.space("medium")
st.subheader("O que vem depois")

mobilidade, outros = st.columns(2)
with mobilidade.container(border=True, height="stretch"):
    st.markdown("#### :material/directions_bus: Mobilidade")
    st.markdown("Transporte público e deslocamento no DF.")
    st.badge("Próximo", color="gray")
with outros.container(border=True, height="stretch"):
    st.markdown("#### :material/add_circle: E mais")
    st.markdown("Novos temas a partir dos dados abertos do DF.")
    st.badge("Em breve", color="gray")

st.space("small")
st.caption(
    "Atualizado em 18/12/2026 · Dados abertos e oficiais do Distrito Federal",
    text_alignment="center",
)
