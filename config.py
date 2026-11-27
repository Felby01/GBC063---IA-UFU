# config.py
# Ajuste aqui. Todos os arquivos leem estes valores.

# corrida
N_CORRIDAS = 15              # corridas por sessão
N_SESSOES_TREINO = 500     # sessões de treino
N_SESSOES_AVALIACAO = 200   # sessões usadas na comparação final

# checkpoint: o treino retoma daqui
PASTA_RESULTADOS = "resultados"
ARQUIVO_CHECKPOINT = "checkpoint_dqn.pt"
SALVAR_A_CADA = 1000         # sessões

# DQN
GAMMA = 0.95
LR = 1e-3
BATCH = 64
MEMORIA_MAX = 10000
MIN_MEMORIA = 500
ATUALIZA_ALVO = 200
EPS_INICIO = 1.0
EPS_FIM = 0.05
EPS_DECAI = 0.9995           # decaimento lento, por causa do treino longo

# recompensas
PESO_PASSO = 1.0
PENALIDADE_FALENCIA = -1.0