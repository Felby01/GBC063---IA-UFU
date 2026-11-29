# ambiente.py
import random
import itertools
import torch
import torch.nn as nn

import config


# chance de vitória de cada posição de força, medida nas simulações (sem evento)
CHANCE_POR_POSICAO = [0.54, 0.26, 0.12, 0.05, 0.02, 0.006]


class Corrida_Env:

    def __init__(self):
        self.nome_do_cavalos = ["Cavalo Azul", "Cavalo Verde", "Cavalo Vermelho",
                                "Cavalo Amarelo", "Cavalo Roxo", "Cavalo Branco"]
        self.n_cavalos = len(self.nome_do_cavalos)
        self.atributos = ["velocidade_maxima", "aceleracao", "vigor"]

        self.n_corridas = config.N_CORRIDAS
        self.rnd_eve = {"velocidade_aumentada": 1.25, "lentidao": 0.75,
                        "odd_aumentada": 1.5, "odd_reduzida": 0.5,
                        "vigor_divino": 1, "cansaco": 30}
        self.ordens = list(itertools.permutations(range(self.n_cavalos)))
        self.podios = list(itertools.permutations(range(self.n_cavalos), 3))

        self.cansaco_por_corrida = 10
        self.recuperacao = 0.5
        self.desgaste_por_corrida = 1

        self.saldo_inicial = 100
        self.range_aposta = [0,0.02,0.04, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35,
                             0.5, 0.65, 0.75, 0.85, 0.9, 0.95, 1]
        self.bonus_ordem = 0.5

        self.pontos_totais = 100
        self.pontos_minimos = 25

    def reset(self):
        self.saldo = self.saldo_inicial
        self.corrida_atual = 0
        self.ultima_nao_apostou = False
        self.cavalos = []
        extra = self.pontos_totais - self.pontos_minimos * len(self.atributos)

        for i in range(self.n_cavalos):
            sorteio = [random.random() ** 2 for _ in self.atributos]
            soma = sum(sorteio)
            cavalo = {"nome": self.nome_do_cavalos[i], "cansaco": 0, "desgaste": 0}
            for j, nome_atributo in enumerate(self.atributos):
                cavalo[nome_atributo] = round(self.pontos_minimos + extra * sorteio[j] / soma, 2)
            cavalo["forca"] = round(cavalo["velocidade_maxima"] * 0.8
                                    + cavalo["aceleracao"] * 0.2
                                    + cavalo["vigor"] * 0.5, 2)
            self.cavalos.append(cavalo)

        # odd justa = 1 / chance, com margem da casa. Chance vem da posição de força.
        for cavalo in self.cavalos:
            posicao = sum(1 for outro in self.cavalos if outro["forca"] > cavalo["forca"])
            chance = CHANCE_POR_POSICAO[posicao]
            cavalo["odd"] = round((1 / chance) * (1 - config.MARGEM_CASA) * config.CALIBRACAO_ODDS, 2)

        self.sortear_corrida()

    def sortear_corrida(self):
        self.evento_atual = random.choice(list(self.rnd_eve))
        nomes = [c["nome"] for c in self.cavalos]
        self.afetados = random.sample(nomes, self.n_cavalos // 2)

    def forca_na_corrida(self, cavalo):
        forca = cavalo["forca"]
        afetado = cavalo["nome"] in self.afetados
        if afetado and self.evento_atual == "velocidade_aumentada":
            forca *= config.EFEITO_VELOCIDADE
        elif afetado and self.evento_atual == "lentidao":
            forca *= config.EFEITO_LENTIDAO
        if not (afetado and self.evento_atual == "vigor_divino"):
            fadiga = cavalo["cansaco"] + cavalo["desgaste"]
            forca *= max(0.1, 1 - fadiga / 100)
        return forca

    def odd_da_corrida(self, cavalo):
        odd = cavalo["odd"]
        if cavalo["nome"] in self.afetados:
            if self.evento_atual == "odd_aumentada":
                odd *= config.EFEITO_ODD_ALTA
            elif self.evento_atual == "odd_reduzida":
                odd *= config.EFEITO_ODD_BAIXA
        return odd

    def correr(self, passos=20):
        posicoes = {c["nome"]: 0.0 for c in self.cavalos}
        self.trajetoria = [dict(posicoes)]
        for _ in range(passos):
            for cavalo in self.cavalos:
                sorte = random.uniform(0.9, 1.1)
                posicoes[cavalo["nome"]] += self.forca_na_corrida(cavalo) * sorte / 100
            self.trajetoria.append(dict(posicoes))
        return sorted(posicoes, key=posicoes.get, reverse=True)

    def atualizar_fadiga(self):
        for cavalo in self.cavalos:
            afetado = cavalo["nome"] in self.afetados
            if afetado and self.evento_atual == "vigor_divino":
                continue
            fator = 1 - cavalo["vigor"] / 100
            cavalo["cansaco"] = cavalo["cansaco"] * self.recuperacao + self.cansaco_por_corrida * fator
            cavalo["desgaste"] += self.desgaste_por_corrida * fator

    def step(self, cavalo_escolhido, acao_fracao, ordem_prevista=None):
        if self.ultima_nao_apostou and acao_fracao == 0:
            acao_fracao = 1
        self.ultima_nao_apostou = (acao_fracao == 0)
        self.ultima_fracao_usada = self.range_aposta[acao_fracao]
        saldo_antes = self.saldo

        aposta = self.saldo * self.range_aposta[acao_fracao]
        self.ultima_aposta = aposta
        self.saldo -= aposta

        if self.evento_atual == "cansaco":
            for cavalo in self.cavalos:
                if cavalo["nome"] in self.afetados:
                    cavalo["cansaco"] += self.rnd_eve["cansaco"]

        ranking = self.correr()
        self.ultimo_ranking = ranking
        cavalo = self.cavalos[cavalo_escolhido]

        if ranking[0] == cavalo["nome"]:
            self.saldo += aposta * self.odd_da_corrida(cavalo)
            if ordem_prevista is not None:
                ordem_real = [self.nome_do_cavalos.index(n) for n in ranking[:3]]
                if tuple(ordem_prevista) == tuple(ordem_real):
                    self.saldo += aposta * self.bonus_ordem

        self.atualizar_fadiga()
        self.corrida_atual += 1
        recompensa = self.saldo - saldo_antes
        done = self.corrida_atual >= self.n_corridas or self.saldo <= 0
        if not done:
            self.sortear_corrida()
        return recompensa, done

    def estado(self):
        lista = []
        for c in self.cavalos:
            lista += [c["velocidade_maxima"] / 100, c["aceleracao"] / 100, c["vigor"] / 100,
                      c["cansaco"] / 100, c["desgaste"] / 100, c["odd"] / 40]
        lista += [self.saldo / self.saldo_inicial, self.corrida_atual / self.n_corridas]
        lista += [1.0 if e == self.evento_atual else 0.0 for e in self.rnd_eve]
        return torch.tensor(lista, dtype=torch.float32)


class RedeDQN(nn.Module):
    def __init__(self, n_entradas, n_acoes):
        super().__init__()
        self.camadas = nn.Sequential(
            nn.Linear(n_entradas, 64), nn.ReLU(),
            nn.Linear(64, 64), nn.ReLU(),
            nn.Linear(64, n_acoes),
        )

    def forward(self, x):
        return self.camadas(x)