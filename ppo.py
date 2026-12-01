# ppo.py
import json
import os

import numpy as np
import gymnasium as gym
from gymnasium import spaces
from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import CheckpointCallback

import config
from ambiente import Corrida_Env
from agente import decodificar


class CorridaGym(gym.Env):
    def __init__(self):
        super().__init__()
        self.env = Corrida_Env()
        self.env.reset()
        n_obs = len(self.env.estado())
        n_acoes = self.env.n_cavalos * len(self.env.range_aposta) * len(self.env.podios)
        self.observation_space = spaces.Box(low=-np.inf, high=np.inf, shape=(n_obs,), dtype=np.float32)
        self.action_space = spaces.Discrete(n_acoes)

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        self.env.reset()
        return self.env.estado().numpy(), {}

    def step(self, acao):
        cavalo, fracao, ordem = decodificar(int(acao), self.env)
        saldo_antes = self.env.saldo
        _, done = self.env.step(cavalo, fracao, ordem)
        recompensa = (self.env.saldo - saldo_antes) / self.env.saldo_inicial
        if done and self.env.saldo <= 0:
            recompensa += config.PENALIDADE_FALENCIA
        return self.env.estado().numpy(), recompensa, done, False, {}


if __name__ == "__main__":
    os.makedirs(config.PASTA_RESULTADOS, exist_ok=True)
    caminho_modelo = os.path.join(config.PASTA_RESULTADOS, "ppo_corrida")
    passos_por_sessao = config.N_CORRIDAS

    callback = CheckpointCallback(
        save_freq=50_000,
        save_path=config.PASTA_RESULTADOS,
        name_prefix="ppo_checkpoint",
    )

    if os.path.exists(caminho_modelo + ".zip"):
        # retoma o treino salvo: a contagem de passos continua de onde parou
        modelo = PPO.load(caminho_modelo, env=CorridaGym())
        passos_feitos = modelo.num_timesteps
        print(f"modelo carregado: {passos_feitos} passos já treinados "
              f"({passos_feitos // passos_por_sessao} sessões)")
        passos_extra = config.N_SESSOES_TREINO * passos_por_sessao
        modelo.learn(total_timesteps=passos_extra, callback=callback,
                     reset_num_timesteps=False)
    else:
        print("sem modelo salvo: PPO começa do zero")
        modelo = PPO("MlpPolicy", CorridaGym(), verbose=1, n_steps=2048)
        modelo.learn(total_timesteps=config.N_SESSOES_TREINO * passos_por_sessao,
                     callback=callback)

    modelo.save(caminho_modelo)

    # avaliação: uma sessão = N_CORRIDAS passos
    env = CorridaGym()
    finais = []
    for _ in range(config.N_SESSOES_AVALIACAO):
        obs, _ = env.reset()
        done = False
        while not done:
            acao, _ = modelo.predict(obs, deterministic=True)
            obs, _, done, _, _ = env.step(acao)
        finais.append(env.env.saldo)

    with open(os.path.join(config.PASTA_RESULTADOS, "saldos_ppo.json"), "w") as f:
        json.dump({"avaliacao": finais}, f)

    lista = sorted(finais)
    print(f"PPO | média: {sum(lista)/len(lista):.2f} | mediana: {lista[len(lista)//2]:.2f} "
          f"| acima de 100: {sum(s > 100 for s in lista)/len(lista):.1%}")