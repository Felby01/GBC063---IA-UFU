# agente.py
import copy
import json
import os
import random
from collections import deque

import torch
import torch.nn as nn

import config
from ambiente import Corrida_Env, RedeDQN


def decodificar(acao, env):
    n_fracoes = len(env.range_aposta)
    n_podios = len(env.podios)
    cavalo = acao // (n_fracoes * n_podios)
    resto = acao % (n_fracoes * n_podios)
    fracao = resto // n_podios
    segundo_terceiro = env.podios[resto % n_podios]
    podio = (cavalo,) + tuple(c for c in segundo_terceiro if c != cavalo)[:2]
    return cavalo, fracao, podio


def escolher_acao(rede, estado, epsilon, n_acoes):
    if random.random() < epsilon:
        return random.randrange(n_acoes)
    with torch.no_grad():
        return int(rede(estado).argmax())


def treinar_passo(rede, alvo, otimizador, memoria):
    lote = random.sample(memoria, config.BATCH)
    estados = torch.stack([e[0] for e in lote])
    acoes = torch.tensor([e[1] for e in lote])
    recompensas = torch.tensor([e[2] for e in lote], dtype=torch.float32)
    proximos = torch.stack([e[3] for e in lote])
    fins = torch.tensor([e[4] for e in lote], dtype=torch.float32)

    q_atual = rede(estados).gather(1, acoes.unsqueeze(1)).squeeze(1)
    with torch.no_grad():
        q_proximo = alvo(proximos).max(1).values
        q_alvo = recompensas + config.GAMMA * q_proximo * (1 - fins)

    perda = nn.functional.smooth_l1_loss(q_atual, q_alvo)
    otimizador.zero_grad()
    perda.backward()
    otimizador.step()


def salvar_checkpoint(caminho, rede, alvo, otimizador, epsilon, passos, sessoes, saldos):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    torch.save({
        "rede": rede.state_dict(),
        "alvo": alvo.state_dict(),
        "otimizador": otimizador.state_dict(),
        "epsilon": epsilon,
        "passos": passos,
        "sessoes": sessoes,
        "saldos": saldos,
    }, caminho)


def treinar(n_sessoes=None, caminho_checkpoint=None,
            retomar=True, callback=None):
    
    env = Corrida_Env()
    env.reset()
    n_entradas = len(env.estado())
    n_acoes = env.n_cavalos * len(env.range_aposta) * len(env.podios)

    rede = RedeDQN(n_entradas, n_acoes)
    alvo = copy.deepcopy(rede)
    otimizador = torch.optim.Adam(rede.parameters(), lr=config.LR)
    memoria = deque(maxlen=config.MEMORIA_MAX)

    caminho = caminho_checkpoint or os.path.join(
    config.PASTA_RESULTADOS,
    config.ARQUIVO_CHECKPOINT
                                                )
    
    epsilon, passos, sessoes_feitas, saldos = config.EPS_INICIO, 0, 0, []

    if retomar and os.path.exists(caminho):
        ck = torch.load(caminho)
        rede.load_state_dict(ck["rede"])
        alvo.load_state_dict(ck["alvo"])
        otimizador.load_state_dict(ck["otimizador"])
        epsilon, passos = ck["epsilon"], ck["passos"]
        sessoes_feitas, saldos = ck["sessoes"], ck["saldos"]
        print("-" * 75, f"\ncheckpoint carregado: {sessoes_feitas} sessões já treinadas")
    else:
        print("sem checkpoint: treino começa do zero")

    # meta desta execução: quantas sessões NOVAS treinar agora
    meta = sessoes_feitas + (
    n_sessoes if n_sessoes is not None
    else config.N_SESSOES_TREINO
                            )
    
    
    print(f"\nNesta execução treinarei {config.N_SESSOES_TREINO} sessões a mais | meta: {meta})\n")
    # memória começa vazia ao retomar (não é salva, para manter o arquivo leve)
    while sessoes_feitas < meta:
        env.reset()
        done = False
        while not done:
            estado = env.estado()
            acao = escolher_acao(rede, estado, epsilon, n_acoes)
            cavalo, fracao, ordem = decodificar(acao, env)
            variacao, done = env.step(cavalo, fracao, ordem)
            r = config.PESO_PASSO * variacao / env.saldo_inicial
            if done and env.saldo <= 0:
                r += config.PENALIDADE_FALENCIA

            memoria.append((estado, acao, r, env.estado(), float(done)))
            passos += 1
            if len(memoria) >= config.MIN_MEMORIA:
                treinar_passo(rede, alvo, otimizador, memoria)
            if passos % config.ATUALIZA_ALVO == 0:
                alvo.load_state_dict(rede.state_dict())

        saldos.append(env.saldo)
        sessoes_feitas += 1
        epsilon = max(config.EPS_FIM, epsilon * config.EPS_DECAI)

        if callback is not None:
            media_atual = sum(saldos[-200:]) / len(saldos[-200:])

            callback(
                sessoes_feitas,
                meta,
                env.saldo,
                media_atual,
                epsilon
            )

        if sessoes_feitas % 200 == 0:
            media = sum(saldos[-200:]) / len(saldos[-200:])
            print(f"sessão {sessoes_feitas} | média últimas 200: {media:.2f} | epsilon: {epsilon:.3f}")

        if sessoes_feitas % config.SALVAR_A_CADA == 0:
            salvar_checkpoint(caminho, rede, alvo, otimizador, epsilon, passos, sessoes_feitas, saldos)

    salvar_checkpoint(caminho, rede, alvo, otimizador, epsilon, passos, sessoes_feitas, saldos)
    print(f"\nsessoes treinadas {sessoes_feitas}\n", "-" * 75 ,"\n")
    return rede, saldos


def carregar_rede():
    env = Corrida_Env()
    env.reset()
    rede = RedeDQN(len(env.estado()), env.n_cavalos * len(env.range_aposta) * len(env.podios))
    caminho = os.path.join(config.PASTA_RESULTADOS, config.ARQUIVO_CHECKPOINT)
    rede.load_state_dict(torch.load(caminho)["rede"])
    return rede


def avaliar(agir, n=None):
    n = n or config.N_SESSOES_AVALIACAO
    env = Corrida_Env()
    finais = []
    for _ in range(n):
        env.reset()
        done = False
        while not done:
            cavalo, fracao, ordem = agir(env)
            _, done = env.step(cavalo, fracao, ordem)
        finais.append(env.saldo)
    return finais


def main():
    os.makedirs(config.PASTA_RESULTADOS, exist_ok=True)
    rede, saldos_treino = treinar()

    n_acoes = Corrida_Env().n_cavalos * len(Corrida_Env().range_aposta) * len(Corrida_Env().podios)

    def agir_aleatorio(env):
        return decodificar(random.randrange(n_acoes), env)

    def agir_dqn(env):
        with torch.no_grad():
            return decodificar(int(rede(env.estado()).argmax()), env)

    base = avaliar(agir_aleatorio)
    aprendido = avaliar(agir_dqn)

    with open(os.path.join(config.PASTA_RESULTADOS, "saldos_dqn.json"), "w") as f:
        json.dump({"treino": saldos_treino, "aleatorio": base, "dqn": aprendido}, f)

    for nome, lista in [("aleatório", base), ("DQN", aprendido)]:
        lista = sorted(lista)
        media = sum(lista) / len(lista)
        mediana = lista[len(lista) // 2]
        acima = sum(s > 100 for s in lista) / len(lista)
        print(f"{nome} | média: {media:.2f} | mediana: {mediana:.2f} | acima de 100: {acima:.1%}")


if __name__ == "__main__":
    main()