# comparar.py
import json
import os

import matplotlib.pyplot as plt

import config

pasta = config.PASTA_RESULTADOS
with open(os.path.join(pasta, "saldos_dqn.json")) as f:
    dqn = json.load(f)
with open(os.path.join(pasta, "saldos_ppo.json")) as f:
    ppo = json.load(f)

# aprendizado do DQN
treino = dqn["treino"]
janela = 200
suav = [sum(treino[max(0, i - janela):i + 1]) / len(treino[max(0, i - janela):i + 1])
        for i in range(len(treino))]
plt.figure(figsize=(10, 4))
plt.plot(treino, alpha=0.2, label="saldo por sessão")
plt.plot(suav, label=f"média móvel ({janela})")
plt.axhline(100, color="red", linestyle="--", label="saldo inicial")
plt.yscale("log")
plt.xlabel("sessão de treino")
plt.ylabel("saldo final (escala log)")
plt.title("Aprendizado do DQN")
plt.legend()
plt.savefig(os.path.join(pasta, "aprendizado_dqn.png"), dpi=150)

# comparação dos três
limite = 300
plt.figure(figsize=(10, 4))
plt.hist([min(s, limite) for s in dqn["aleatorio"]], bins=40, alpha=0.5, label="aleatório")
plt.hist([min(s, limite) for s in dqn["dqn"]], bins=40, alpha=0.5, label="DQN")
plt.hist([min(s, limite) for s in ppo["avaliacao"]], bins=40, alpha=0.5, label="PPO")
plt.axvline(100, color="red", linestyle="--", label="saldo inicial")
plt.xlabel(f"saldo final da sessão (acima de {limite} aparece em {limite})")
plt.ylabel("nº de sessões")
plt.title("Aleatório x DQN x PPO")
plt.legend()
plt.savefig(os.path.join(pasta, "comparacao_tres.png"), dpi=150)
print("gráficos salvos na pasta resultados")