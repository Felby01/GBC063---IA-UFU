# grafico_ppo.py
# Gera o gráfico de aprendizado do PPO a partir do modelo salvo.
import json
import os

import matplotlib.pyplot as plt

import config
from ppo import CorridaGym
from stable_baselines3 import PPO

CAMINHO_MODELO = os.path.join(config.PASTA_RESULTADOS, "ppo_corrida")
N_SESSOES = 100000   # mesmo número de sessões da avaliação

modelo = PPO.load(CAMINHO_MODELO, env=CorridaGym())
env = CorridaGym()

saldos = []
for _ in range(N_SESSOES):
    obs, _ = env.reset()
    done = False
    while not done:
        acao, _ = modelo.predict(obs, deterministic=False)
        obs, _, done, _, _ = env.step(acao)
    saldos.append(env.env.saldo)

with open(os.path.join(config.PASTA_RESULTADOS, "saldos_ppo_treino.json"), "w") as f:
    json.dump({"treino": saldos}, f)

janela = 50
suav = [sum(saldos[max(0, i - janela):i + 1]) / len(saldos[max(0, i - janela):i + 1])
        for i in range(len(saldos))]

plt.figure(figsize=(10, 4))
plt.plot(saldos, alpha=0.3, label="saldo por sessão")
plt.plot(suav, label=f"média móvel ({janela})")
plt.axhline(100, color="red", linestyle="--", label="saldo inicial")
plt.yscale("log")
plt.xlabel("sessão")
plt.ylabel("saldo final (escala log)")
plt.title("PPO: saldo por sessão")
plt.legend()
plt.savefig(os.path.join(config.PASTA_RESULTADOS, "aprendizado_ppo.png"), dpi=150)
print("gráfico salvo: resultados/aprendizado_ppo.png")