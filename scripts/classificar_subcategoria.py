"""
scripts/classificar_subcategoria.py

Subcategorização temática do corpus HD atual (427 registros,
data/corpus_historia_direito_1994_2024.csv: 420 aceitos pelo modelo e 7
incluídos por validação humana em 28/12/2026, ids 421 a 427). Herda o classificador
original (Estudos anteriores/subcategorizar_hd.py, calibrado sobre o
corpus de 246 registros de junho/2026) e o estende em dois pontos,
decididos com o usuário em 2026-08-24:

  1. Nova subcategoria HDIND — Direito e Povos Indígenas. Não existia na
     taxonomia original; sua ausência fazia 9 trabalhos sobre povos
     indígenas (SPI, Kaingang, Pankararu, Cinta-Larga, Kadiwéu...)
     caírem espalhados e inconsistentes em HDC, HDESC, HDPJ ou
     INDETERMINADO. Ver bloco de indicadores abaixo.

  2. Os 194 registros que entraram no corpus entre a versão de 246 e a
     atual de 420 (incluindo os 36 do eixo "cultura jurídica") nunca
     tinham passado pelo classificador. Rodar o dicionário de regex
     original neles sozinho deixou 65 (15,5%) sem subcategoria
     (INDETERMINADO) — o dicionário foi calibrado num corpus pequeno e
     não generaliza bem. Os 65 foram lidos manualmente (título +
     resumo) e a decisão de cada um está no override MANUAL_65_POR_ID
     abaixo, documentada caso a caso.

Taxonomia (11 subcategorias + flag REVISAR):
  TMHD  — Teoria, Metodologia e Historiografia Jurídica
  HDC   — História Constitucional e do Estado
  HDPEN — História do Direito Penal, Processual e Criminológico
  HDPRIV— História do Direito Privado (Civil, Família, Propriedade, Comercial)
  HDPJ  — História do Pensamento e da Cultura Jurídica
  HDESC — Direito e Escravidão / Raça / Pós-abolição
  HDTRAB— História Social do Direito do Trabalho
  HDGEN — Direito e Gênero / Mulheres
  HDINST— História das Instituições Jurídicas
  HDIC  — Direito Internacional, Comparado, Romano e Canônico
  HDIND — Direito e Povos Indígenas
  REVISAR — Possível não-HD; recomendar exclusão do corpus

Rodar:
  python3 scripts/classificar_subcategoria.py
Produz:
  data/corpus_subcategorias.csv (id, subcategoria, subcategoria_desc,
  origem_classificacao) — juntado ao corpus principal em global.R via
  left_join por id. NÃO altera corpus_historia_direito_1994_2024.csv.
"""

import re, unicodedata
from collections import Counter
import pandas as pd


def norm(texto):
    if not texto: return ""
    t = unicodedata.normalize("NFKD", str(texto))
    t = "".join(c for c in t if not unicodedata.combining(c))
    return t.upper().strip()


# ─────────────────────────────────────────────────────────
# Indicadores por subcategoria  (padrão, pontuação)
# Aplicados sobre: norm(TÍTULO) + " " + norm(RESUMO[:600])
# ─────────────────────────────────────────────────────────

SUBCAT = {

"TMHD": [
    (r'\bHISTORIOGRAFIA\s+(JURIDICA|DO\s+DIREITO)\b',         6),
    (r'\bHISTORIA\s+DO\s+DIREITO\b.*\bMETODO\w*\b|\bMETODO\w*\b.*\bHISTORIA\s+DO\s+DIREITO\b', 5),
    (r'\bEPISTEMOLOGI\w+\b.*\bHISTORI\w+\b|\bHISTORI\w+\b.*\bEPISTEMOLOGI\w+\b', 5),
    (r'\bCONCEITOS?\s+HISTORICOS?\s+BASICOS?\b|\bBEGRIFFSGESCHICHTE\b|\bKOSELLECK\b', 6),
    (r'\bHESPANHA\b|\bGROSSI\b.*\bPAOLO\b|\bPIETRO\s+COSTA\b',4),
    (r'\bFILOSOFIA\s+DA\s+HISTORIA\b',                        5),
    (r'\bTEORIA\s+DA\s+HISTORIA\b|\bHISTORIOGRAFIA\b',        3),
    (r'\bHISTORIA\s+DO\s+TEMPO\s+PRESENTE\b',                 4),
    (r'\bNARRATIVA\b.*\bDIREITO\b.*\bHISTORIA\b',             3),
    (r'\bTEORIA\s+(GERAL\s+)?DO\s+DIREITO\b.*\bHISTORI\w+\b', 3),
    (r'\bMETODO\s+HISTORICO\b|\bMETODOLOGIA\s+HISTORICA\b',   4),
    (r'\bHISTORIA\s+DO\s+DIREITO\b',                          2),   # weak
],

"HDC": [
    (r'\bASSEMBLEIA\s+(GERAL\s+)?CONSTITUINTE\b',              6),
    (r'\bCONSTITUICAO\s+DE\s+(1824|1891|1934|1937|1946|1988)\b', 5),
    (r'\bHISTORIA\s+CONSTITUCIONAL\b',                         6),
    (r'\bCONSTITUCIONALISMO\b.*\b(HISTORICO|BRASILEIRO|FORMACAO|SECULO)\b', 4),
    (r'\bPODER\s+MODERADOR\b|\bPODER\s+EXECUTIVO\b.*\bHISTORI\w+\b', 5),
    (r'\bPRIMEIRA\s+REPUBLICA\b|\bESTADO\s+NOVO\b|\bERA\s+VARGAS\b', 3),
    (r'\bFEDERALIS\w+\b.*\b(HISTORICO|SECULO|Imperio|REPUBLICA)\b', 4),
    (r'\bSEPARACAO\s+DE\s+PODERES\b.*\b(HISTORI|SECULO|REPUBLICA)\b', 3),
    (r'\bESTADO\s+DE\s+SITIO\b.*\b(HISTORICO|SECULO|REPUBLICA|BAHIA)\b', 4),
    (r'\bINTERVENCAO\s+FEDERAL\b',                             4),
    (r'\bCONSTITUINTE\b',                                      3),
    (r'\bHISTORIA\s+DO\s+ESTADO\b|\bFORMACAO\s+DO\s+ESTADO\b', 4),
    (r'\bDIREITO\s+ADMINISTRATIVO\b.*\b(HISTORICO|VARGAS|PERIODO|SECULO)\b', 4),
    (r'\bCONTENCIOSO\s+ADMINISTRATIVO\b.*\bIMPERIO\b',         5),
    (r'\bFEDERACAO\b.*\b(BARBOSA|IMPERIAL|REPUBLICA|1891)\b',  4),
    (r'\bEUGENIA\b.*\bCONSTITUI\w+\b|\bCONSTITUI\w+\b.*\bEUGENIA\b', 4),
    (r'\bREPUBLICA\s+VELHA\b|\bIMPERIO\s+DO\s+BRASIL\b',       3),
    (r'\bLAICIDADE\b.*\b(1891|CONSTITUI|HISTORICA)\b',         4),
],

"HDPEN": [
    (r'\bDIREITO\s+PENAL\b.*\b(HISTORICO|SECULO|COLONIAL|IMPERIO|REPUBLICA)\b', 5),
    (r'\bCODIGO\s+PENAL\b.*\b(1890|1830|1940|IMPERIAL|HISTORICO)\b', 6),
    (r'\bCRIMINALISACAO\b.*\b(HISTORICA|SECULO|COLONIAL|MULHER|CLASSE)\b', 5),
    (r'\bCRIMINOLOGIA\b.*\b(HISTORICA|SECULO|POSITIVISMO)\b',  5),
    (r'\bPOSITIVISMO\s+CRIMINOLOGICO\b',                       6),
    (r'\bCONTROLE\s+PENAL\b.*\b(HISTORICO|SECULO|COLONIAL|ESCRAV)\b', 5),
    (r'\bPROCESSO\s+(CRIME|PENAL|CRIMINAL)\b.*\b(HISTORICO|SECULO|COLONIAL|INQUISITORIAL)\b', 5),
    (r'\bPRISAO\b.*\b(HISTORICA|SECULO|COLONIAL|ORIGEM)\b',    4),
    (r'\bVADIAGEM\b|\bCRIMINOS\w+\s+CORRIGERE\b',              6),
    (r'\bINQUISICAO\b|\bINQUISITORIAL\b',                      5),
    (r'\bPENAS?\s+CRUEIS?\b|\bACOITAMENTO\b',                  5),
    (r'\bBELLE\s+EPOQUE\b.*\bPENAL\b|\bPENAL\b.*\bBELLE\s+EPOQUE\b', 5),
    (r'\bPUNICAO\b.*\b(HISTORICA|SECULO|COLONIAL|ESTRUTURA|SOCIAL)\b', 4),
    (r'\bCRIME\s+DE\s+(DEFLORAMENTO|SEDUC|HONRA|ESTUPRO)\b',   5),
    (r'\bCRIMINALIDADE\b.*\b(HISTORICA|SECULO|SEXUAL)\b',      4),
    (r'\bDELITOS?\s+ETILICOS?\b|\bEMBRIAGUEZ\b.*\bCRIMINALIDADE\b', 5),
    (r'\bPROCESSO\s+INQUISITORIAL\b',                          6),
    (r'\bJURI\b.*\b(HISTORICO|CORONA|CANGACO)\b',              4),
    (r'\bMALLEUS\s+MALEFICARUM\b',                             6),
    (r'\bCODIGO\s+PENAL\b',                                    2),   # weak
],

"HDPRIV": [
    (r'\bCODIGO\s+CIVIL\b.*\b(HISTORICO|IMPERIO|SECULO|1916|1917|CODIFICACAO)\b', 6),
    (r'\bCODIFICACAO\s+CIVIL\b|\bCODIGO\s+POSSIVEL\b',        6),
    (r'\bSESMARIAS?\b|\bPROPRIEDADE\s+(PRIVADA|FUNDIARIA)\b.*\b(HISTORICA|MODERNA|SECULO)\b', 5),
    (r'\bDIREITO\s+DE\s+PROPRIEDADE\b.*\b(HISTORICO|SECULO|COLONIAL)\b', 5),
    (r'\bCONTRATO\w*\b.*\b(HISTORICO|SECULO|1850|COMERCIAL)\b', 4),
    (r'\bCODIGO\s+COMERCIAL\b.*\b(1850|HISTORICO)\b',          6),
    (r'\bDIREITO\s+PRIVADO\b.*\b(HISTORICO|SECULO|FORMACAO)\b', 4),
    (r'\bFAMILIA\b.*\b(HISTORICA|COLONIAL|SECULO|DIREITO)\b',  4),
    (r'\bMATRIMONIO\b.*\b(HISTORICO|COLONIAL|NULIDADE)\b',     5),
    (r'\bADOCAO\b.*\b(HISTORICA|SECULO|CIVIL)\b',              4),
    (r'\bHERANCA\b.*\b(HISTORICA|COLONIAL)\b|\bTESTAMENTO\b.*\b(HISTORICO|COLONIAL)\b', 4),
    (r'\bDESAPROPRIACAO\b.*\b(1826|1830|1850|HISTORICO|SECULO|ABSOLUTISMO)\b', 5),
    (r'\bALMOTACARIA\b|\bPOSTURAS\s+MUNICIPAIS\b',             6),
    (r'\bCODIFICACAO\b',                                       2),   # weak
],

"HDPJ": [
    (r'\bPENSAMENTO\s+(JURIDICO|CONSTITUCIONAL|CIVILISTA)\b.*\b(HISTORICO|SECULO|IMPERIAL|REPUBLICANO)\b', 5),
    (r'\bCULTURA\s+JURIDICA\b',                                5),
    (r'\bJURISTA\w*\b.*\b(HISTORICO|SECULO|IMPERIAL|REPUBLICANO|OITOCENTISTA)\b', 4),
    (r'\bINTELECTUAL\s+(POLEMISTA|JURIDICO|OITOCENTISTA)\b',  5),
    (r'\bESCOLA\s+DO\s+RECIFE\b|\bBEVILAQUA\b|\bCLOVIS\b',   6),
    (r'\bNINA\s+RODRIGUES\b|\bFLORESTAN\s+FERNANDES\b|\bCASTRO\s+NUNES\b', 5),
    (r'\bHISTORIA\s+DO\s+PENSAMENTO\s+(JURIDICO|CONSTITUCIONAL|TRIBUTARIO)\b', 6),
    (r'\bDOUTRINA\b.*\b(HISTORICA|SECULO|JURIDICA\s+BRASILEIRA)\b', 4),
    (r'\bHISTORIA\s+INTELECTUAL\b.*\b(JURIDICO|JURISTAS)\b',  6),
    (r'\bKELSEN\b.*\b(HISTORICO|SECULO|SCHMITT|CONSTITUICION)\b', 4),
    (r'\bSCHMITT\b.*\b(HISTORICO|ESTADO|BRASIL)\b',           4),
    (r'\bHOBBES\b.*\b(HISTORICO|SECULO|CONFLITO|POLITICO)\b',  4),
    (r'\bLAS\s+CASAS\b|\bVITORIA\b.*\bFRANCISCO\b',           5),
    (r'\bSALUTATI\b|\bHUMANISMO\s+ITALIANO\b',                6),
    (r'\bJURISTA\w*\s+HISTORIADOR\b',                          6),
    (r'\bJURISTA\w*\b.*\bDITADURA\b|\bDITADURA\b.*\bJURISTA\w*\b', 4),
    (r'\bTRADICAO\s+JURIDICA\b',                              4),
    (r'\bPONTES\s+DE\s+MIRANDA\b',                            5),
    (r'\bADAM\s+SMITH\b.*\bJUSTICA\b|\bJUSTICA\b.*\bADAM\s+SMITH\b', 4),
    (r'\bCIENCIA\s+JURIDICA\b.*\b(HISTORICO|SECULO|ALBORES)\b', 5),
    (r'\bHISTORIA\s+(DA\s+)?CIENCIA\s+JURIDICA\b',            5),
    (r'\bCONCEITO\s+DE\s+DIREITO\b.*\b(HISTORICO|VARGAS)\b',  4),
],

"HDESC": [
    (r'\bESCRAVIDAO\b|\bESCRAVOS?\b|\bESCRAVIZAD\w+\b',       5),
    (r'\bABOLICAO\b',                                          4),
    (r'\bQUILOMBO\w*\b',                                       5),
    (r'\bPOS.ABOLICAO\b|\bPOS\s+ABOLICAO\b',                  5),
    (r'\bTRABALHO\s+(ESCRAVO|COMPULSORIO|FORCADO)\b',         5),
    (r'\bSERVIDAO\b.*\b(HISTORICA|COLONIAL|SECULO)\b',        4),
    (r'\bNEGRO\b.*\b(HISTORICO|SECULO|DIREITO|JURIDICO)\b',   4),
    (r'\bRACISMO\b.*\b(HISTORICO|SECULO|JURIDICO)\b',         4),
    (r'\bPARTUS\s+SEQUITUR\s+VENTREM\b',                      7),
    (r'\bSEGURO\w*\s+DE\s+ESCRAVOS?\b',                       7),
    (r'\bLEI\s+DO\s+(VENTRE\s+LIVRE|SEXAGENARIO\w*)\b',       6),
    (r'\bCOLONIZACAO\b.*\b(AFRICANA|ESCRAVIDAO|NEGROS?)\b',   4),
    (r'\bDIASPORA\b.*\b(AFRICANA|NEGRA)\b.*\b(HISTORICO|JURIDICO|DIREITO)\b', 4),
    (r'\bIRMANDADE\w*\s+(NEGRA|DOS\s+HOMENS\s+PRETOS)\b',     6),
    (r'\bPERSONALIDADE\s+JURIDICA\b.*\bESCRAVISTA\b|\bESCRAVISTA\b.*\bPERSONALIDADE\b', 6),
    (r'\bESTATUTO\s+JURIDICO\b.*\b(ESCRAVO|NEGRO)\b',         6),
    (r'\bSENZALA\b|\bCARCERE\b.*\bESCRAV\w+\b',               5),
    (r'\bCADERNETA\s+POLICIAL\b|\bNEOESCRAVISTA\b',           6),
    (r'\bVENTRE\s+ESCRAVIZAD\w+\b',                           6),
    (r'\bAPAGAMENTO\s+JURIDICO\b.*\bESCRAVIDAO\b',            6),
],

"HDTRAB": [
    (r'\bDIREITO\s+DO\s+TRABALHO\b.*\b(HISTORICO|FORMACAO|SECULO|REPUBLICA|VARGAS)\b', 5),
    (r'\bHISTORIA\w*\s+DO\s+TRABALHO\b',                      6),
    (r'\bLEGISLACAO\s+TRABALHISTA\b.*\b(HISTORICO|VARGAS|REPUBLICA|FORMACAO)\b', 5),
    (r'\bQUESTAO\s+SOCIAL\b.*\b(REPUBLICA|SECULO|HISTORICO)\b', 5),
    (r'\bGREVE\b.*\b(HISTORICA|REPUBLICA|SECULO|CONSTITUCIONAL)\b', 5),
    (r'\bOPERARI\w+\b.*\b(HISTORICO|SECULO|FORMACAO|DIREITO)\b', 4),
    (r'\bTRABALHISMO\b',                                       6),
    (r'\bCONSOLIDACAO\s+DAS\s+LEIS\s+DO\s+TRABALHO\b|\bCLT\b.*\b(HISTORICO|FORMACAO|ORIGEM)\b', 5),
    (r'\bSINDICAT\w+\b.*\b(HISTORICO|VARGAS|SECULO|CONSTITUCIONAL)\b', 4),
    (r'\bDIREITOS?\s+TRABALHISTAS?\b.*\b(HISTORICO|FORMACAO|SECULO)\b', 5),
    (r'\bTRABALHO\s+COMPULSORIO\b|\bTRABALHO\s+FORCADO\b',    4),
    (r'\bORGANIZACAO\s+INTERNACIONAL\s+DO\s+TRABALHO\b|\bOIT\b.*\b(HISTORICO|SECULO|CONVENCAO)\b', 4),
    (r'\bFEDERACAO\s+(BRASILEIRA\s+)?DO\s+PROGRESSO\s+FEMININO\b', 5),
    (r'\bCONFLITO\w*\s+DE\s+GREVE\b|\bHISTORIA\s+CONSTITUCIONAL\b.*\bGREVE\b', 5),
    (r'\bMOVIMENTOS?\s+SOCIAIS?\b.*\bTRABALHADOR\w*\b.*\b(HISTORICO|SECULO|DIREITO)\b', 4),
    (r'\bTRABALHO\b.*\b(HISTORICO|SECULO|COLONIAL|REPUBLICA|VARGAS)\b', 2), # weak
],

"HDGEN": [
    (r'\bMULHERES?\b.*\b(HISTORICO|SECULO|COLONIAL|CRIMINALI|DIVORCIO|CONSTITUIN|VOTO)\b', 5),
    (r'\bFEMINISTA\b.*\b(HISTORICO|JURIDICO|CONSTITUIN|SECULO)\b', 4),
    (r'\bGENERO\b.*\b(HISTORICO|SECULO|JURIDICO|COLONIAL|CRIMINALIZ)\b', 4),
    (r'\bDIVORCIO\b.*\b(HISTORICO|COLONIAL|SECULO|NULIDADE)\b', 5),
    (r'\bPATRIARCAL\b.*\b(HISTORICO|SECULO|COLONIAL|SERTOES)\b', 4),
    (r'\bHONRA\b.*\b(HISTORICO|SECULO|CRIME|COLONIAL)\b',     4),
    (r'\bCRIMINALIZACAO\s+DAS\s+MULHERES\b',                  6),
    (r'\bRESISTENCIA\s+FEMININA\b|\bMULHERES\s+E\s+OS\s+TERMOS\b', 6),
    (r'\bVOTO\s+FEMININO\b|\bALISTAI\b.*\bELEITORAS\b',       6),
    (r'\bTRABALHADORAS\s+DOMESTICAS\b.*\b(CONSTITUIN|HISTORICO)\b', 5),
    (r'\bMULHERES?\b.*\bCONSTITUINTE\s+DE\s+(1987|1988)\b',   6),
    (r'\bFEMINICIDIO\b.*\b(HISTORICO|CRIMINALIZACAO)\b',       4),
    (r'\bSEXUALIDADE\b.*\b(HISTORICO|SECULO|COLONIAL|JURIDICO)\b', 4),
    (r'\bINCAPACIDADE\s+DAS\s+MULHERES\b|\bCONCEPCAO\s+HISTORICO.JURIDICA\b.*\bMULHER\b', 6),
    (r'\bMULHER\s+HONESTA\b|\bMORAL\s+CATOLIC\w+\b.*\bMULHER\b', 5),
    (r'\bCRIMINALIZACAO\b.*\b(ABORTO|AUTOABORTO)\b',           5),
],

"HDINST": [
    (r'\bOUVIDOR\w*\b',                                        6),
    (r'\bMAGISTRADOS?\b.*\b(HISTORICO|COLONIAL|SECULO|BRASIL)\b', 5),
    (r'\bTRIBUNAL\b.*\b(HISTORICO|COLONIAL|RELACAO|SECULO|IMPERIAL)\b', 4),
    (r'\bFACULDADE\s+DE\s+DIREITO\b.*\b(HISTORICO|SECULO|FORMACAO|FUNDACAO|ESCRAVIDAO)\b', 5),
    (r'\bENSINO\s+(JURIDICO|DO\s+DIREITO)\b.*\b(HISTORICO|SECULO|FUNDACAO|PRIMORDIOS)\b', 5),
    (r'\bACADEMIA\s+DE\s+DIREITO\b',                          6),
    (r'\bCURSOS?\s+DE\s+DIREITO\b.*\b(HISTORICO|SECULO|CRIACAO|FORMACAO)\b', 5),
    (r'\bINSTITUTO\s+DOS\s+ADVOGADOS\b',                      6),
    (r'\bIMPRENSA\b.*\b(JURIDICA|HISTORICA)\b|\bREVISTA\b.*\b(JURIDICA|HISTORICO)\b.*\b(SECULO|HISTORICO|1862)\b', 5),
    (r'\bJURISTA\w*\b.*\b(DITADURA|1964|ESTADO\s+NOVO)\b',    4),
    (r'\bREFORMA\s+(FRANCISCO\s+CAMPOS|POMBALIN\w*)\b|\bPOMBALIN\w*\b', 6),
    (r'\bCAMPO\s+JURIDICO\b.*\b(HISTORICO|HABITUS|FORMACAO)\b', 4),
    (r'\bPROFISSAO\s+JURIDICA\b.*\b(HISTORICA|SECULO)\b',     4),
    (r'\bMINISTERIO\s+PUBLICO\b.*\b(HISTORICO|FORMACAO|REPUBLICA)\b', 4),
    (r'\bJURISTAS.POLITICOS\b|\bJURISTAS\s+E\s+DITADURA\b',   5),
    (r'\bFORMACAO\s+(SOCIAL\s+E\s+POLITICA\s+)?DOS\s+JURISTAS\b', 5),
    (r'\bLITERATURA\s+JURIDICA\b.*\b(SECULO|HISTORICO)\b',    4),
    (r'\bCONSELHO\s+DE\s+ESTADO\b.*\b(IMPERIAL|HISTORICO)\b', 5),
    (r'\bALMOTACARIA\b|\bPOSTURAS\s+MUNICIPAIS\b',            6),
],

"HDIC": [
    (r'\bDIREITO\s+INTERNACIONAL\b.*\b(HISTORICO|SECULO|PENAL|GENTES)\b', 5),
    (r'\bDIREITO\s+(ROMANO|CANONICO)\b',                       5),
    (r'\bIURISDICTIO\b|\bIUS\s+DICERE\b',                      7),
    (r'\bTRIBUNAL\s+DE\s+NUREMBERG\b|\bNUREMBERG\b',          7),
    (r'\bMONARQUIA\s+CATOLIC\w+\b|\bHISPANO.COLONIAL\b',       6),
    (r'\bSEGUNDA\s+ESCOLASTICA\b|\bSALMANTICENSIS\b|\bCURSUS\s+SALMANTICENSIS\b', 7),
    (r'\bTRATADO\s+DE\s+LEGIBUS\b|\bDIREITO\s+NATURAL\b.*\b(HISTORICO|SECULO|ESCOLASTICA)\b', 5),
    (r'\bDIREITO\s+DAS\s+GENTES\b|\bDIREITO\s+INTERNACIONALS?\b.*\bGENTES\b', 6),
    (r'\bPETITION\s+OF\s+RIGHT\b|\bRULE\s+OF\s+LAW\b.*\b(HISTORICO|SECULO)\b', 6),
    (r'\bLUSO.BRASILEIR\w+\b|\bPORTUGAL\b.*\b(HISTORICO|SECULO|JURIDICO)\b', 4),
    (r'\bCOLONIALISMO\b.*\b(HISTORICO|JURIDICO|INTERNACIONAL)\b', 4),
    (r'\bHISTORIA\s+DO\s+DIREITO\s+INTERNACIONAL\b',           7),
    (r'\bDIREITO\s+COMPARADO\b.*\b(HISTORICO|SECULO)\b',       4),
    (r'\bCARTA\s+DAS\s+MULHERES\b|\bMULHERES\s+BRASILEIRAS\b.*\bCONSTITUINTES\b', 3),
    (r'\bSA\s+VIANNA\b|\bINTERNACIONALISTA\b.*\bBRASILEIRO\b.*\b(HISTORICO|SECULO)\b', 5),
    (r'\bMONROE\b|\bWESTFALIA\b|\bGROCIUS\b',                 5),
    (r'\bCOLUCCIO\s+SALUTATI\b|\bHUMANISMO\s+ITALIANO\b',     6),
    (r'\bPETICAO\s+DO\s+DIREITO\b',                            6),
    (r'\bIBERO.AMERICANO\b.*\b(HISTORICO|CONSTITUCIONAL)\b',   4),
],

"HDIND": [
    # Categoria nova (2026-08-24) — ver nota no cabeçalho do arquivo.
    (r'\bPOVOS?\s+IND[IÍ]GENAS?\b',                            6),
    (r'\bIND[IÍ]GENA\w*\b.*\b(DIREITO|HISTORIC|JURIDIC|TERRA|CONSTITUI)\b', 5),
    (r'\b[IÍ]NDIOS?\b.*\b(DIREITO|HISTORIC|JURIDIC|TERRA|PROTECAO)\b', 5),
    (r'\bSERVICO\s+DE\s+PROTECAO\s+AO\s+INDIO\b|\bSPI\b.*\bINDIGENA\b', 6),
    (r'\bKAINGANG\b|\bPANKARARU\b|\bCINTA.?LARGA\b|\bKADIWEU\b|\bBOTOCUDOS\b|\bGUARANI\b.*\bTERRA\b', 6),
    (r'\bRELATORIO\s+FIGUEIREDO\b',                             6),
    (r'\bTERRAS?\s+IND[IÍ]GENAS?\b|\bDEMARCACAO\b.*\bIND[IÍ]GENA\b', 6),
    (r'\bPOVOS?\s+ORIGINARI\w+\b',                              5),
    (r'\bTUTELA\s+IND[IÍ]GENA\b|\bCATEQUESE\b.*\bIND[IÍ]GENA\b', 5),
],

"REVISAR": [
    # Sinais de pesquisa claramente contemporânea / não histórica
    (r'\bCOMPLIANCE\b',                                        8),
    (r'\bWEBJORNALISMO\b|\bFUTEBOL\b.*\bCORRUPCAO\b',         10),
    (r'\bBOLSA\s+FAMILIA\b',                                   8),
    (r'\bCONSELHO\s+TUTELAR\b',                               8),
    (r'\bSENEGALES\w+\b',                                      8),
    (r'\bUSINAS?\s+DO\s+RIO\s+MADEIRA\b',                      8),
    (r'\bCRISE\s+FINANCEIRA\s+INTERNACIONAL\b',                8),
    (r'\bEFICACI\w+\s+DOS\s+CONTRATOS\b.*\bIMOVEIS?\b',        10),
    (r'\bEFICACIA\b.*\bCOMPRA\s+E\s+VENDA\b',                  10),
    (r'\bLEI\s+N.?\s*12\.619\b|\bCAMINHONEIRO\b',             8),
    (r'\bCAPITALISMO\s+APOCALIPTICO\b',                        8),
    (r'\bDESAPROPRIACAO\b.*\bNEOLIBERAL\b',                   8),
    (r'\bIMPACTOS?\s+(DA|DAS)\s+(LEI|REFORMA)\b',              6),
    (r'\bPOLITICA\s+ECONOMICA\b.*\bPRE.HISTORIA\b',            7),  # "pré-história" do direito econômico = EH but borderline
],

}


# ─────────────────────────────────────────────────────────
# Atribuições manuais (sobrepõem classificação automática)
# Chave: fragmento normalizado do título (primeiros 55 chars)
# ─────────────────────────────────────────────────────────

MANUAIS = {
    # INDETERMINADO → subcategoria correta
    "BRASIL E ARGENTINA: DAS ORIGENS A AFIRMACAO DOS ESTADOS":   "HDC",
    "A INVENCAO DO DIREITO PELO OCIDENTE UMA INVESTIGACAO FACE":  "HDIC",
    "REVOLUCAO MEXICANA: O DIREITO EM TEMPOS DE TRANSFORMACAO":   "HDC",
    "A CONSTRUCAO DO MANDADO DE SEGURANCA: POR UMA HISTORIA DAS": "HDINST",
    "O JUIZ CONSERVADOR DA NACAO BRITANICA NO BRASIL OITOCENTIST":"HDINST",
    "AUSENCIA DE DIREITOS: DISCUSSOES SOBRE A FORMACAO TERRITORI": "HDC",
    "AS ACOES DO ESTADO NA DITADURA CIVIL-MILITAR: A VIOLACAO DO": "HDC",
    "ENTRE O COLONIAL E O DITATORIAL: NARRATIVAS TESTEMUNHAIS DO": "HDESC",
    "A RELIGIOSIDADE DO ESTADO LAICO E A SECULARIZACAO DO SAGRADO":"HDC",
    "O PARAISO VISTO DO NORTE: RACA E DIREITO NAS COMPARACOES EN": "HDESC",
    "FAZENDA PINHEIRO EM BELEM: HISTORIA, GESTAO E DESTINACAO DE": "HDPRIV",
    "NARRATIVA DO DIREITO E O DIREITO COMO NARRATIVA EM HANNAH A": "TMHD",
    "O SER INDIGENA NA HISTORIA INSTITUCIONAL BRASILEIRA: PARDISM":"HDESC",
    "DIREITOS HUMANOS E REDEMOCRATIZACAO: O CONSELHO DE DEFESA DO":"HDC",
    "ANALISE JURIDICA DA FORMACAO DA MOEDA BRASILEIRA: 1850-1862": "HDC",
    "ELOS ENTRE O JURIDICO E O VIVIDO: A DIMENSAO CONSTITUCIONAL": "HDGEN",
    "RECLAIMING CIVILIZATION: SELECTED LATIN AMERICAN EXPERIENCES":"HDIC",
    "A CABANAGEM ENQUANTO PARADIGMA DE COMPREENSAO DO ESTADO DE E":"HDC",
    "\"HOUVE MAO MAIS PODEROSA\"?: A INDEPEDENCIA DO BRASIL COMO M": "HDC",
    "HOUVE MAO MAIS PODEROSA?: A INDEPEDENCIA DO BRASIL COMO MOME":"HDC",
    # ── correções de categoria (HDC, HDESC, TMHD, HDTRAB etc.) ────────
    # HDC → REVISAR
    "COMPETENCIA ADMINISTRATIVA AMBIENTAL: CRITERIOS PARA REPARTIC": "REVISAR",
    "FEDERACAO E TRIBUTACAO NO BRASIL: ENTRE CRISES CONSTITUINTE E": "REVISAR",
    "PARTIDOS POLITICOS E A ESTABILIDADE POLITICA BRASILEIRA APOS": "REVISAR",
    "AS RELACOES DE TRABALHO NO BRASIL: UM ENFOQUE A PARTIR DA OIT": "REVISAR",
    "MORTE E VIDA DO CONSTITUCIONALISMO ANIMAL BRASILEIRO: A TUTE":  "REVISAR",
    "LAICIDADE, LIBERDADE RELIGIOSA E SUAS CONSTRUCOES NO ESTADO B": "REVISAR",
    # HDC → outras
    "A FORMACAO DO BRASIL PELA LEGISLACAO: ANALISE E CRITICA DA UT": "HDC",
    "O MUNICIPIO BRASILEIRO AUTONOMIA JURIDICA NA COLONIZACAO, IMP": "HDC",
    "O VAZIO DA TERRA: ANALISE DOS DEBATES PARLAMENTARES EM TORNO": "HDC",
    "REVOLTA DOS POSSEIROS: DIREITO ADMINISTRATIVO E MODERNIZACAO": "HDC",
    "AS LEIS HIGIENISTAS DO FINAL DO SECULO XIX E A HISTORIA DA SA": "HDC",
    "CONSTITUCIONALISMO MULTICULTURAL E CIMARRONAJE: ONDE ESTA SAN": "HDC",
    # HDESC → REVISAR
    "A PROIBICAO INTERNACIONAL DO TRABALHO ESCRAVO E A COOPERACAO": "REVISAR",
    "TRABALHO COMPULSORIO NO SUDESTE DO PARA: UMA NOVA ESCRAVIDAO": "REVISAR",
    "ESCRAVIDAO, ONTEM E HOJE: ASPECTOS JURIDICOS E ECONOMICOS DE": "REVISAR",
    "TRABALHO DECENTE E BEM VIVER: ENLACE NECESSARIO PARA A CONSTR": "REVISAR",
    "RESISTENCIAS E EXPRESSIVIDADES: CONTRIBUICOES DA LITERATURA N": "REVISAR",
    "DIREITOS HUMANOS E LITERATURA NA DIASPORA AFRICANA BRASILEIRA": "REVISAR",
    "A RESISTENCIA INDIGENA NA AMERICA LATINA: ASPECTOS SOCIAMBIEN": "REVISAR",
    # HDESC → HDPEN
    "PEQUENA HISTORIA DA VADIAGEM NO RIO DE JANEIRO:  A CRIMINALI": "HDPEN",
    # HDESC → HDESC (reclassificar de HDINST)
    "A RESISTENCIA ESCRAVA NOS TRIBUNAIS: AS ACOES CIVEIS DE LIBER":"HDESC",
    # TMHD → REVISAR
    "O MINISTERIO PUBLICO SOBRE O OLHAR DO OUTRO: UMA EXPERIENCIA": "REVISAR",
    "DECOLONIZAR O PENSAMENTO JURIDICO SOBRE OS DISCURSOS DE ODIO": "REVISAR",
    "DIREITO ECONOMICO DAS FERROVIAS: ANALISE DO PROCESSO DE DESES": "REVISAR",
    "O GENERO NO DIREITO PENAL BRASILEIRO: DA CRIMINALIZACAO DO FE": "REVISAR",
    "CONTRIBUICOES DA TEORIA MARXISTA DA DEPENDENCIA PARA ANALISAR": "REVISAR",
    "REPARACOES POR COLONIALISMO E ESCRAVIDAO NAS EX-COLONIAS BRIT": "REVISAR",
    "AUTODETERMINACAO E POS-COLONIALISMO NO DIREITO INTERNACIONAL": "REVISAR",
    "HORIZONTE, TEORIA E LINGUAGEM DA RESPONSABILIDADE JURIDICA":   "REVISAR",
    "HORIZONTE, TEORIA E LINGUAGEM DA RESPONSABILIDADE JURIDICA":   "REVISAR",
    # TMHD → categorias corretas
    "A EVOLUCAO LEGISLATIVA FACE AO CONCUBINATO: UMA ANALISE HISTO":"HDPRIV",
    "CODIGO E TECNICA: A REFORMA PENAL BRASILEIRA DE 1940, TECNIZA":"HDPEN",
    "TITULO  A ALMOTACARIA E O DIREITO NA VILA DE CURITIBA (1737-1": "HDINST",
    "FORMACAO DAS IDEIAS DE CLASSE E TRABALHISMO NO BRASIL: O DIRE": "HDTRAB",
    "PLURALISMO NORMATIVO E RELACOES LABORAIS NA EPOCA MODERNA: PA": "HDTRAB",
    "UM JURISTA-HISTORIADOR NO BRASIL OITOCENTISTA: USOS E CONCEP": "HDPJ",
    "A REORGANIZACAO DOS INSTITUTOS DE PREVIDENCIA E O PROCESSO DE":"HDTRAB",
    "PESSOAS, BICHOS E BONDES: MOVIMENTACOES PELA CIDADE E NORMATI":"HDINST",
    "ESTADO DE DIREITO, CIDADANIA E SUBJETIVIDADE":                 "HDPJ",
    # HDTRAB → HDC
    "O MUNICIPIO BRASILEIRO AUTONOMIA JURIDICA NA COLONIZACAO, IMP": "HDC",
    "O DEBATE SOBRE A FORMA JURIDICA NA DINAMICA HISTORICA E ECONO": "HDPJ",
    "O ESTADO EM BENJAMIN CONSTANT: SEU FUNDAMENTO NA HISTORIA DA": "HDPJ",
    "A ORIGEM DOS DIREITOS DE PERSONALIDADE NA HISTORIA A PARTIR D": "HDPJ",
    "DOCE EXPLORACAO: PERCEPCOES DO TRABALHADOR RURAL DO SETOR SUC": "REVISAR",
    # HDPJ → HDIC
    "CULTURA JURIDICA E TRADICAO: O CONFLITO ENTRE OS USOS E COSTU":"HDIC",
    # HDPJ → HDESC
    "PLURALISMO JURIDICO AFRODIASPORICO E AS IRMANDADES NEGRAS NO": "HDESC",
    # HDPJ → TMHD
    "ESTADO DE DIREITO, CIDADANIA E SUBJETIVIDADE":                 "HDPJ",
    # HDIC → HDINST
    "OS PRECEDENTES NA HISTORIA DO DIREITO PROCESSUAL CIVIL BRASI": "HDINST",
    # HDGEN → HDPJ
    "LITERATURA A VARIAS MAOS: OS \"ACCOMMODADOS AO FORO DO BRAZIL\"":"HDPJ",
    # HDGEN → REVISAR
    "O DIREITO AS SEXUALIDADES: (RE)PENSANDO A PUNICAO FEMININA A": "REVISAR",
    # HDC → HDPRIV
    "SOCIEDADES ANONIMAS E SOCIEDADES POR QUOTAS DE RESPONSABILIDA":"HDPRIV",
    # INDETERMINADO → REVISAR (não-HD confirmado por leitura do título)
    "DA PREVENCAO E DA REPRESSAO A EVASAO E A ELISAO TRIBUTARIA N":"REVISAR",
    "LIMITES DO INTERVENCIONISMO JUDICIAL NO PROCESSO ELEITORAL B": "REVISAR",
    "O DIALOGO CONSTITUCIONAL ENTRE INDIGENAS E NAO INDIGENAS: A": "REVISAR",
    "A POLITICA CRIMINAL ALTERNATIVA : A PROTECAO LIBERTARIA DE B":"REVISAR",
    "OS POVOS INDIGENAS BRASILEIROS E A TRANSICAO PARADIGMATICA:": "REVISAR",
    "ZONA FRANCA DE MANAUS: A ESSENCIALIDADE CONSTITUCIONAL DE UM":"REVISAR",
    "A PARTICIPACAO DA CRIANCA E DO ADOLESCENTE NO PROCEDIMENTO J": "REVISAR",
    "TRANSFORMACAO DOS DIREITOS E SUA CONTRIBUICAO NA EXTENSAO DO":"REVISAR",
    "AS NARRATIVAS TESTEMUNHAIS COMO FORMAS DE EFETIVACAO DE DIRE": "REVISAR",
    "A INFLUENCIA RELIGIOSA EM BELEM DO PARA: ANALISE DAS ESTRATEG":"REVISAR",
    "A ETICA DA ALTERIDADE NA CONCEPCAO, COMPREENSAO E IMPLEMENTA":"REVISAR",
    "A USUCAPIAO EXTRAJUDICIAL COMO FORMA DE REGULARIZACAO IMBILI":"REVISAR",
    "A USUCAPIAO EXTRAJUDICIAL COMO FORMA DE REGULARIZACAO IMOBIL":"REVISAR",
    "O TRABALHO DE CUIDADO REMUNERADO EM DOMICILIO COMO ESPECIE J":"REVISAR",
    "POVOS INDIGENAS, VIDA NUA E POLITICA DE MORTE: A PROPOSTA DE":"REVISAR",
    # Corrigir REVISAR → categoria real (período histórico claro no título)
    "DA REPUBLICA VELHA A ERA VARGAS: A EVOLUCAO DA POLITICA ECON": "HDC",
}


def chave_manual(titulo):
    """Retorna os primeiros 55 chars normalizados do título."""
    return norm(str(titulo or ""))[:55]


def classificar(titulo, resumo):
    # Verificar atribuição manual primeiro
    chave = chave_manual(titulo)
    for prefixo, cat_manual in MANUAIS.items():
        if chave.startswith(prefixo[:55]):
            scores_dummy = {cat: 0 for cat in SUBCAT}
            scores_dummy[cat_manual] = 99
            return cat_manual, scores_dummy

    t  = norm(titulo)
    r  = norm(str(resumo)[:800] if resumo else "")
    tx = t + " " + r

    scores = {cat: 0 for cat in SUBCAT}

    for cat, indicadores in SUBCAT.items():
        for pattern, pts in indicadores:
            if re.search(pattern, tx):
                # Bônus se o padrão bate no TÍTULO
                bonus = round(pts * 0.4) if re.search(pattern, t) else 0
                scores[cat] += pts + bonus

    # Se REVISAR tem score alto → marcar e não atribuir subcategoria temática
    if scores["REVISAR"] >= 8:
        return "REVISAR", scores

    # Remover REVISAR para o ranking temático
    scores_tematicos = {k: v for k, v in scores.items() if k != "REVISAR"}

    melhor      = max(scores_tematicos, key=lambda k: scores_tematicos[k])
    melhor_pts  = scores_tematicos[melhor]

    if melhor_pts == 0:
        return "INDETERMINADO", scores

    return melhor, scores


# ─────────────────────────────────────────────────────────
# Descrições e cores
# ─────────────────────────────────────────────────────────

DESCRICOES = {
    "TMHD":   "Teoria, Metodologia e Historiografia Jurídica",
    "HDC":    "História Constitucional e do Estado",
    "HDPEN":  "História do Direito Penal, Processual e Criminológico",
    "HDPRIV": "História do Direito Privado",
    "HDPJ":   "História do Pensamento e da Cultura Jurídica",
    "HDESC":  "Direito e Escravidão / Raça / Pós-abolição",
    "HDTRAB": "História Social do Direito do Trabalho",
    "HDGEN":  "Direito e Gênero / Mulheres",
    "HDINST": "História das Instituições Jurídicas",
    "HDIC":   "Direito Internacional, Comparado, Romano e Canônico",
    "HDIND":  "Direito e Povos Indígenas",
    "REVISAR":"Recomenda-se revisar — possível falso HD",
    "INDETERMINADO": "Subcategoria indeterminada",
}



# ─────────────────────────────────────────────────────────
# Overrides manuais dos 65 registros que a rodada automática deixou
# INDETERMINADO no corpus atual de 420 (2026-08-24). Cada um foi lido
# (título + resumo) e classificado manualmente. Chave: id da linha em
# data/corpus_historia_direito_1994_2024.csv.
# ─────────────────────────────────────────────────────────

MANUAL_65_POR_ID = {
    3: "HDPJ", 8: "HDPEN", 12: "HDPJ", 13: "HDPEN", 19: "HDINST", 20: "HDPRIV",
    22: "HDINST", 27: "HDC", 33: "HDPJ", 35: "HDC", 37: "HDPRIV", 42: "HDPRIV",
    46: "HDTRAB", 71: "HDIC", 76: "HDPRIV", 92: "HDPEN", 93: "HDINST", 96: "HDIC",
    99: "TMHD", 102: "HDC", 123: "HDPEN", 129: "HDC", 132: "HDC", 133: "HDINST",
    151: "HDTRAB", 154: "HDPRIV", 173: "HDPJ", 175: "HDC", 177: "HDIND",
    184: "HDTRAB", 190: "HDTRAB", 205: "HDC", 208: "HDPJ", 210: "HDPRIV",
    215: "HDIC", 221: "HDPRIV", 232: "HDPJ", 250: "HDC", 255: "HDINST",
    262: "HDESC", 267: "HDPEN", 269: "HDTRAB", 286: "HDPJ", 304: "HDIND",
    306: "HDC", 314: "HDPEN", 318: "HDPJ", 320: "HDIND", 321: "HDIC", 350: "HDIC",
    353: "HDPJ", 357: "HDPRIV", 361: "HDIND", 370: "HDTRAB", 380: "HDPJ",
    381: "HDTRAB", 385: "HDC", 386: "HDC", 394: "HDC", 405: "HDESC", 406: "HDIC",
    412: "HDPEN", 415: "HDINST", 417: "HDTRAB", 420: "HDGEN",
    426: "HDTRAB",  # incluído na validação humana de 28/12/2026
}

# Registros já classificados automaticamente (em outra subcategoria) que,
# por leitura, são centralmente sobre povos indígenas e foram realocados
# para a nova categoria HDIND (ver nota no cabeçalho).
REALOCAR_PARA_HDIND = {230, 254, 280, 366, 397}

# Caso Febrônio Índio do Brasil (medida de segurança): o dicionário indicava
# HDC por causa do termo "Constituição"; o objeto é penal.
REALOCAR_PARA_HDPEN = {424}

# Sinalizados como REVISAR pelo dicionário, reexaminados e mantidos no
# corpus pelo pesquisador em 28/12/2026, com tema atribuído.
MANTIDOS_APOS_REVISAO = {263: "HDC", 335: "HDESC", 344: "HDPRIV"}

# Revisão dos temas de 28/12/2026: 96 trabalhos cujo tema, atribuído pelo
# dicionário ou caso a caso, foi corrigido segundo o objeto principal da
# pesquisa. Decisões do pesquisador, registradas em CSV. Prevalece sobre
# todas as regras acima.
CAMINHO_REVISAO = "data/revisao_temas_validacao_humana.csv"

ORDEM = ["HDC", "HDPJ", "HDPEN", "HDTRAB", "HDPRIV", "HDESC", "HDIC", "TMHD",
         "HDINST", "HDGEN", "HDIND", "REVISAR", "INDETERMINADO"]


def main():
    caminho_corpus = "data/corpus_historia_direito_1994_2024.csv"
    caminho_saida = "data/corpus_subcategorias.csv"

    df = pd.read_csv(caminho_corpus)
    revisao = pd.read_csv(CAMINHO_REVISAO).set_index("id")["subcategoria"].to_dict()
    total = len(df)

    linhas = []
    contagem = Counter()
    for _, row in df.iterrows():
        rid = row["id"]
        if rid in MANUAL_65_POR_ID:
            subcat = MANUAL_65_POR_ID[rid]
            origem = "manual (INDETERMINADO na rodada automática)"
        else:
            subcat, _ = classificar(row["titulo"], row["resumo"])
            origem = "automático"
            if rid in REALOCAR_PARA_HDIND:
                subcat = "HDIND"
                origem = "manual (realocado de outra subcategoria para HDIND)"
            elif rid in REALOCAR_PARA_HDPEN:
                subcat = "HDPEN"
                origem = "manual (realocado de HDC para HDPEN)"
            elif rid in MANTIDOS_APOS_REVISAO:
                subcat = MANTIDOS_APOS_REVISAO[rid]
                origem = "manual (sinalizado REVISAR, mantido pelo pesquisador)"
        if rid in revisao:
            subcat = revisao[rid]
            origem = "manual (revisão dos temas, aprovada pelo pesquisador)"
        contagem[subcat] += 1
        linhas.append({
            "id": rid,
            "subcategoria": subcat,
            "subcategoria_desc": DESCRICOES.get(subcat, ""),
            "origem_classificacao": origem,
        })

    pd.DataFrame(linhas).to_csv(caminho_saida, index=False)

    print("=" * 72)
    print(f"SUBCATEGORIZAÇÃO — corpus HD atual ({total} registros)")
    print("=" * 72)
    for cat in ORDEM:
        n = contagem.get(cat, 0)
        if n == 0:
            continue
        print(f"  {cat:14s} {n:3d}  ({n / total * 100:5.1f}%)  {DESCRICOES.get(cat, '')}")
    extras = {k: v for k, v in contagem.items() if k not in ORDEM}
    for cat, n in extras.items():
        print(f"  {cat:14s} {n:3d}  ({n / total * 100:5.1f}%)  {DESCRICOES.get(cat, '')}")
    print(f"  {'TOTAL':14s} {total:3d}  (100.0%)")
    print("=" * 72)
    print(f"OK: {caminho_saida}")


if __name__ == "__main__":
    main()
