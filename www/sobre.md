## Sobre o banco

Este aplicativo disponibiliza, para consulta e download, um corpus de **427 teses e
dissertações em História do Direito**, produzidas em Programas de Pós-Graduação em
Direito no Brasil entre **1994 e 2024**. O aplicativo é o resultado parcial do Projeto
de Pesquisa "Os 30 anos de História do Direito no Brasil: uma análise do banco de
teses e dissertações da CAPES (1994-2024)", desenvolvido pelo Prof. Dr. Rafael Lamera
Giesta Cabral, do PPGD da Universidade Federal Rural do Semi-Árido – Ufersa.

O corpus foi construído a partir da consolidação de levantamentos de corpus na base de
dados da CAPES com os descritores "História", "Historiografia", "Historiográfico" e
"Cultura(s) Jurídica(s)" e passou por um processo de classificação temática, no qual
cada trabalho foi avaliado quanto à sua pertinência ao campo da História do Direito. A
coluna de confiança de classificação (0 a 10) e a justificativa correspondente, quando
exibidas, registram esse processo. As teses e dissertações selecionadas corresponderam
a nível de confiança igual ou maior que nota 5 na classificação.

A classificação segue os critérios epistemológicos de Pietro Costa e Ricardo Marcelo
Fonseca, que distinguem a História do Direito propriamente dita, ou seja, de trabalhos
que tomam o passado como objeto autônomo, com fonte histórica, período datado e método
historiográfico, de escorços históricos, nos quais o passado funciona apenas como pano
de fundo de uma discussão sobre o direito vigente. Cada trabalho pré-selecionado pelo
filtro lexical (ver "Fonte dos dados", abaixo) foi avaliado, a partir do título e do
resumo, por um modelo de linguagem (Claude Sonnet 4.6, da Anthropic), em 2 de julho de
2026. O modelo registrou a decisão, uma nota de confiança de 0 a 10 e uma justificativa.
A nota expressa a segurança declarada pelo próprio modelo, e não uma probabilidade de
acerto. Dos 4.415 candidatos de programas acadêmicos, 420 foram aceitos.

As 168 decisões com nota igual ou inferior a 6 passaram por validação humana. Os 59
trabalhos aceitos nessa faixa foram confirmados. Dos 109 recusados, 102 permaneceram
excluídos e 7 foram incluídos no corpus, identificados pela origem "Validação humana";
neles, a nota refere-se à decisão de recusa do modelo, revertida pelo pesquisador. O
banco reúne, assim, **427 registros**. O protocolo completo está descrito no projeto de
pesquisa mencionado acima (2026-2028) e será publicado como artigo metodológico.

A lista dos 3.995 trabalhos recusados pelo modelo na triagem, com nota, justificativa e
resultado da validação humana, quando houve, está disponível no
[repositório do projeto no GitHub](https://github.com/rafaellamera/banco-teses-dissertacoes-historia-direito/blob/main/data/recusados_triagem.csv).

Cada trabalho recebeu um tema, entre onze subcategorias, atribuído inicialmente por um
dicionário de termos. Em dezembro de 2026, uma revisão assistida por modelo de linguagem
e aprovada pelo pesquisador corrigiu o tema de 96 trabalhos, segundo o objeto principal
de cada pesquisa.

## Fonte dos dados

Banco de Teses e Dissertações da CAPES, área de avaliação Direito (Ciências Sociais
Aplicadas), recorte 1994-2024. A partir de um universo de aproximadamente 68 mil
registros nessa área, um primeiro filtro lexical — ocorrência de "história",
"historiografia", "historiográfico", "cultura jurídica" e da expressão "história do
direito" em título e resumo — selecionou o subconjunto submetido à classificação
temática. A coluna `origem`, visível ao marcar "Mostrar metadados de classificação",
preserva essa distinção. Levantamento realizado no âmbito do projeto de pesquisa
"Trinta Anos de História do Direito no Brasil" (Ufersa, 2026-2028), coordenado por
Rafael Lamera Giesta Cabral (UFERSA).

## Cobertura

- Período: 1994-2024
- Nível: mestrado (dissertação) e doutorado (tese)
- Total de registros: 427 (282 dissertações e 145 teses)
- Última atualização do corpus: 28/12/2026 (a versão anterior tinha 420 registros)
- Regiões: todas as cinco regiões do Brasil, com concentração no Sudeste e Sul

## O que você pode fazer aqui

Filtrar o corpus por ano de defesa, tipo de pesquisa (mestrado/doutorado), programa de
pós-graduação, instituição (IES), região e UF, além de buscar por título, autoria,
orientação e assunto (busca no resumo e no título). Os resultados filtrados, ou a base
completa, podem ser baixados em CSV.

## Como citar

**O aplicativo:**

> CABRAL, Rafael Lamera Giesta. *Banco de Teses e Dissertações em História do Direito
> (1994-2024)*. Aplicativo Shiny interativo. Observatório dos Direitos Sociais do
> Semiárido / DATALAB-ODSS / PPGD-UFERSA, 2026. Disponível em:
> <https://rafaellamera.shinyapps.io/banco-teses-dissertacoes-historia-direito/>.
> Acesso em: [data].

## Licença

Código-fonte licenciado sob [MIT License](LICENSE). Os dados (resumos e metadados de
teses e dissertações) são de origem pública; consulte a fonte listada acima quanto a
eventuais restrições de reuso do texto integral dos resumos.

## Autoria e vínculo institucional

**Rafael Lamera Giesta Cabral**

Professor Associado no curso de Direito e no Programa de Pós-Graduação em Direito da
UFERSA. Coordenador do Observatório dos Direitos Sociais do Semiárido (PPGD-UFERSA).
Editor-Chefe da Revista Jurídica da Ufersa (2017-atual).

[ORCID: 0000-0002-6442-4924](https://orcid.org/0000-0002-6442-4924) | [Currículo Lattes](http://lattes.cnpq.br/8035594335420500) | rafaelcabral@ufersa.edu.br
