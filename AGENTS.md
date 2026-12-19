# CerradoMetrics: contexto para agentes

Soluções de dados públicos sobre o Distrito Federal, em um app Streamlit no ar em
https://cerradometrics.com.br. Tese: dado público que só existe em tabela não é
informação verdadeiramente pública.

## Como trabalhar aqui
- Responder em português, de forma direta. Explicar termo técnico no primeiro uso.
- Autonomia em trabalho mecânico (estrutura, refatoração, boilerplate, ajustes visuais,
  correção de erro com causa clara): fazer por completo e resumir o que mudou.
- Parar e perguntar em decisões de conteúdo: pergunta, indicador, denominador, fonte,
  recorte, interpretação e conclusão. Essas decisões são do autor.
- Tarefa grande: apresentar o plano em etapas, executar após aprovação e parar só nos
  pontos de decisão.
- Nunca entregar análise ou página sem que o autor entenda o porquê de cada número.
- Criticar: apontar furo de raciocínio, risco e escopo inflado. Não elogiar à toa.
- Seguir o Zen do Python (PEP 20): explícito, simples, plano, legível. Nunca silenciar erros.
- Conferir os dados antes de usá-los na etapa seguinte. Nunca inventar número, teste ou resultado.
- Não dar commit nem push sem pedido. Commits em Conventional Commits (feat/fix/docs/chore).

## Escopo atual: saúde no setor público
- Pergunta-guia: **"Onde você mora no DF muda a saúde que você recebe?"**
- Camadas, nesta ordem: oferta (atual) → acesso → resultado.
- Reclamações de ouvidoria são um indicador possível, não a pergunta inteira.
- Exige um de-para entre região de saúde e região administrativa (RA).
- Dar peso à tendência: está melhorando ou piorando?
- Modelos de ML, incluindo gradient boosting na comparação, só depois do descritivo e
  quando houver pergunta e volume de dados que justifiquem.

## Padrão de uma página de história
1. Pergunta no título.
2. Resposta em uma frase, com o número principal.
3. De 3 a 4 grandes números, sempre com denominador (ex.: por 10 mil habitantes) e comparação.
4. No máximo 3 gráficos, cada um com título que afirma algo.
5. "O que isso não diz": limitações em linguagem simples.
6. Metodologia e fontes: data de atualização e link para o dado bruto.

## Estrutura
- `app.py`: configuração e navegação. `st.set_page_config` fica só aqui.
- `paginas/`: uma página por solução. Página nova é registrada com `st.Page` em `app.py`.
- `assets/`: logo e ícones.
- `.streamlit/config.toml`: tema e servidor (só localhost, de propósito; não alterar).
  Cores vêm do tema; evitar fixá-las no código.
- Um único app multipage. O processamento de dados fica separado e gera Parquet;
  a página só lê o resultado.

## Dados
- `data/raw/`: dado bruto, fora do Git (vale no lugar do `./dados/` das skills).
- `data/processed/`: Parquet agregados e sem dado pessoal, versionados, porque o
  servidor é atualizado via `git pull`. Só o que as páginas leem.
- `data/FONTES.md`: origem de cada arquivo (link, data do download, conteúdo).
- `notebooks/`: análises exploratórias.

## Custo e AWS
- Conta AWS **pessoal**, paga pelo autor. Usar ao máximo os recursos gratuitos da AWS,
  com preferência pelos de gratuidade permanente (always free).
- Gratuito não é motivo para usar: serviço novo só entra quando resolver um problema
  que já existe. Se o PC + Git resolve, não criar recurso na nuvem.
- Antes de propor um serviço, conferir na página oficial e informar: tipo de gratuidade
  (permanente, temporária ou crédito), limite, uso estimado e custo depois do limite.
- Nunca criar, ampliar ou ativar recurso que possa gerar cobrança sem aprovação do autor.
- Evitar recurso cobrado por hora ligado (ex.: endpoint do SageMaker). Preferir
  execução sob demanda.
- Custo fixo já aceito: uma instância Lightsail de 1 GB. Não criar outra.

## Visual
- Terra `#A0442C` (primária), céu `#2F6FA8`, verde `#4F6B3A`, fundo `#F7F3EA`, texto `#1F2421`.
- Séries de gráfico na ordem terra, céu, verde. Ipê só para destacar um valor:
  `#C99A12` sobre fundo claro. Não inventar cores.
- Fontes da marca: IBM Plex Sans (texto) e IBM Plex Mono (números). Ainda não aplicadas no app.

## Rodar, testar e publicar
- Local: ativar o `.venv`, `pip install -r requirements.txt`, `streamlit run app.py`
  e abrir http://localhost:8501.
- Não há testes automatizados: antes de commit, rodar o app e abrir todas as páginas.
- Editar só no PC. O servidor é atualizado pelo autor com `git pull` e reinício do serviço.
- Repositório **público**: nunca versionar credencial, chave, IP ou dado pessoal.

## Estado (18/12/2026)
- No ar: páginas Início e Sobre, sem dados.
- Os textos de Início e Sobre ainda trazem a pergunta antiga (reclamações do SUS e dos
  planos de saúde) e precisam ser alinhados ao escopo atual. O card "Saúde" mostra
  "Em produção", mas a página não existe.
- Próximo passo: definir as perguntas da camada de oferta e, para cada uma, indicador,
  denominador e fonte oficial. Só depois baixar dados. Nenhum gráfico antes disso.
