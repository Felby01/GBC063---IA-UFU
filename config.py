# recompensas e regras do jogo
MARGEM_CASA = 0.06            # quanto a casa tira sobre a odd justa
EFEITO_VELOCIDADE = 1.25      # afetado: força x 1.25 (velocidade aumentada)
EFEITO_LENTIDAO = 0.75        # afetado: força x 0.75 (lentidão)
EFEITO_ODD_ALTA = 1.5         # odd do afetado x 1.5 (odd aumentada)
EFEITO_ODD_BAIXA = 0.5        # odd do afetado x 0.5 (odd reduzida)

N_CORRIDAS = 15
N_SESSOES_TREINO = 50000
N_SESSOES_AVALIACAO = 2000
PASTA_RESULTADOS = "resultados"
ARQUIVO_CHECKPOINT = "checkpoint_dqn.pt"
SALVAR_A_CADA = 1000
GAMMA = 0.95
LR = 1e-3
BATCH = 64
MEMORIA_MAX = 10000
MIN_MEMORIA = 500
ATUALIZA_ALVO = 200
EPS_INICIO = 1.0
EPS_FIM = 0.05
EPS_DECAI = 0.9995
PESO_PASSO = 1.0
PENALIDADE_FALENCIA = -1.0
CALIBRACAO_ODDS = 0.81   # reduz todas as odds para a casa ter a margem prevista