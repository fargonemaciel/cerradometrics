# Fontes de dados

Origem de cada arquivo de `data/raw/` (fora do Git). Todos baixados em 18/12/2026.

## CNES: equipes (série mensal) e estabelecimentos (dezembro/2024)
- **Órgão:** Ministério da Saúde / DATASUS.
- **Arquivos:** `raw/cnes/EPDFaamm.dbc` (equipes, 235 meses, de 04/2007 a 10/2026) e
  `raw/cnes/STDF2412.dbc` (estabelecimentos). Nos nomes, `aamm` é ano e mês.
- **Quebra na série:** até 04/2020 a equipe de Saúde da Família usava vários códigos
  (`01`, `02` e outros); em 05/2020 passou ao código `70`, com migração até 07/2020.
  Comparar só de 12/2020 em diante.
- **Links:**
  - ftp://ftp.datasus.gov.br/dissemin/publicos/CNES/200508_/Dados/EP/ (arquivos `EPDF*.dbc`)
  - ftp://ftp.datasus.gov.br/dissemin/publicos/CNES/200508_/Dados/ST/STDF2412.dbc
- **SHA-256 dos arquivos de 12/2024:**
  - EP: `1baf324c61e7a4952d91df36966dfd51ae96697cd59b162b6ed95e121f7ec2c6`
  - ST: `d2a50088852632867477b941c5be081bb016ef64f2deda77d99e9bbf06025a8e`
- **Filtro de equipe de Saúde da Família ativa:** `TIPO_EQP = 70` e `TP_DESAT = 0`.
- **Conferência (12/2024):** 639 equipes em 166 UBS, igual ao Relatório de Gestão 2024 da SES-DF.
- **Cuidado:** em 12/2024, 46 equipes (14 UBS) estão sem região de saúde em `REGSAUDE`. As UBS 1 Asa Sul
  e 1 Lago Sul aparecem na Centro-Sul, mas a SES-DF as coloca na Central.

## Projeções populacionais por RA, 2020-2030
- **Órgão:** IPEDF (antiga Codeplan), abril/2022.
- **Arquivo:** `raw/ipedf/projecoes_populacionais_ra_2020_2030.pdf` (tabelas A.1 e A.2).
- **Link:** https://ipe.df.gov.br/documents/d/ipedf/estudo-projecoes-populacionais-para-as-regioes-administrativas-do-distrito-federal-2020-2030-resultados-pdf
- **SHA-256:** `801d3042a70230e0be163a109de360f2a8068c42cc5568188d775fbef51d5401`
- **Cuidado:** anterior ao Censo 2022. Para 2022, projeta 3.130.014 moradores; o Censo
  contou 2.817.381. Usa 33 RAs.

## PDAD Ampliada 2024: relatórios por RA
- **Órgão:** IPEDF. Coleta de novembro/2023 a outubro/2024.
- **Arquivos:** `raw/pdad2024/`, 37 PDFs (35 RAs, Distrito Federal e área rural).
- **Link:** https://pdad.ipe.df.gov.br (lista em https://pdad.ipe.df.gov.br/api/upts_reports/)
- **Uso:** população e percentual de moradores com plano de saúde.
- **Cuidado:** pesquisa amostral. Os relatórios por RA cobrem só a área urbana; a rural
  (121.759 moradores) está em relatório próprio.

## PDAD Ampliada 2024: microdados de moradores
- **Órgão:** IPEDF. Respostas individuais e anônimas.
- **Arquivos:** `raw/pdad2024/microdados/` (`moradores.zip`, `dicionario_de_variaveis.xlsx`
  e `questionario.pdf`).
- **Links:**
  - https://pdad.ipe.df.gov.br/files/reports/moradores_60wwMwo.zip
  - https://pdad.ipe.df.gov.br/files/reports/dicionario_de_variaveis_pdada_2024_p%C3%BAblico.xlsx
  - https://pdad.ipe.df.gov.br/files/reports/Questionario_PDAD_A_2024_publico_RblethQ.pdf
- **SHA-256 de `moradores.zip`:**
  `94a7e974d088afb0d0bce173f8925fbe86ab4a0c6fe1fd70e27bb20b744beec6`
- **Leitura:** separador `;`, decimal `,`, codificação `utf-8-sig`. DF é `A01uf = 53`.
- **Colunas usadas:** `localidade` (RA; 5336 é a área rural), `A01nficha` (domicílio),
  `G05` (plano de saúde: 1 sim, 2 não, 88888 não sabe) e `peso_mor` (peso do morador).
- **Conferência:** reproduz a população e o percentual com plano dos relatórios das 35 RAs
  e da área rural. O percentual oficial exclui quem respondeu "não sabe".
- **Cuidado:** o arquivo de domicílios retornava erro 404 no site do IPEDF em 18/12/2026.

## Censo 2022: população por RA
- **Órgão:** IBGE, agregados por subdistrito (no DF, o subdistrito é a RA).
- **Arquivo:** `raw/ibge/Agregados_por_subdistritos_basico_BR_20260520.zip`.
- **Link:** ftp://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios/Agregados_por_SubDistrito_csv/Agregados_por_subdistritos_basico_BR_20260520.zip
- **SHA-256:** `e09b32cde22357a2588766c2b1360806850e1d7f5303f42fbfd33c4b65334f67`
- **Leitura:** separador `;`, codificação `latin-1`. DF é `CD_MUN = 5300108`; a população
  está em `v0001`.
- **Conferência:** a soma das 33 RAs dá 2.817.381, o total oficial do DF.
- **Uso:** testar se o resultado se mantém com a população rural incluída.

## Referências consultadas, não guardadas em `raw/`
- **RA por região de saúde:** Relatório Anual 2024 da Região Oeste, SES-DF.
  https://info.saude.df.gov.br/wp-content/uploads/2025/05/05-RELATORIO-ANUAL-2024-OESTE.docx.pdf
- **Total oficial de equipes:** Relatório de Gestão 2024, SES-DF.
  https://info.saude.df.gov.br/wp-content/uploads/2025/04/RGE-2024_VFinal.pdf