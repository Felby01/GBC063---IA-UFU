# pista.py
import sys
import pygame
import torch

import config
from ambiente import Corrida_Env
from agente import carregar_rede, decodificar
from assets import galope, fonte as carregar_fonte
from efeitos import desenhar_efeito
from telas import tabela_painel
from telas import AJUSTE

LARGURA, ALTURA = 1400, 600
PISTA_X0, PISTA_X1 = 40, 700
PAINEL_X = 720
CORES = [(42, 111, 219), (46, 158, 79), (214, 59, 59), (232, 180, 0), (138, 75, 214), (235, 235, 235)]

QUADROS_POR_CORRIDA = 120   # quanto maior, mais devagar a corrida
FPS = 45


def desenhar_pista(tela, fonte, quadro):
    tela.fill((70, 140, 70))
    # arquibancada com torcida ao fundo
    pygame.draw.rect(tela, (90, 90, 110), (0, 0, LARGURA, 50))
    for x in range(10, LARGURA, 14):
        cor = [(230, 80, 80), (240, 200, 60), (80, 160, 240), (250, 250, 250)][(x // 14 + quadro // 8) % 4]
        altura = 10 + ((x // 14 + quadro // 5) % 3) * 3   # torcedores pulando
        pygame.draw.rect(tela, cor, (x, 30 - altura, 8, altura))
    # pista de terra com faixas
    for i in range(6):
        y = 60 + i * 80
        pygame.draw.rect(tela, (196, 150, 96) if i % 2 == 0 else (176, 130, 80),
                         (PISTA_X0, y, PISTA_X1 - PISTA_X0, 80))
    # linha de chegada xadrez
    for k in range(0, 480, 12):
        cor = (255, 255, 255) if (k // 12) % 2 == 0 else (0, 0, 0)
        pygame.draw.rect(tela, cor, (PISTA_X1 - 12, 60 + k, 12, 12))
    tela.blit(fonte.render("CHEGADA", True, (255, 255, 255)), (PISTA_X1 - 70, 22))


def desenhar_cavalo(tela, x, y, indice, afetado, quadro, evento=None):
    sprite = galope(indice, quadro // 3)
    sprite = pygame.transform.scale(sprite, (200, 200))
    tela.blit(sprite, (int(x) - 50, y - 100))
    if afetado and evento:
        desenhar_efeito(tela, evento, int(x), y, quadro)


def coletar_corridas(rede):
    env = Corrida_Env()
    env.reset()
    corridas = []
    done = False
    while not done:
        with torch.no_grad():
            acao = int(rede(env.estado()).argmax())
        cavalo, fracao, ordem = decodificar(acao, env)
        evento, afetados = env.evento_atual, list(env.afetados)
        antes = env.saldo
        _, done = env.step(cavalo, fracao, ordem)
        corridas.append({
            "num": env.corrida_atual, "evento": evento, "afetados": afetados,
            "escolhido": env.nome_do_cavalos[cavalo], "fracao": env.ultima_fracao_usada,
            "antes": antes, "depois": env.saldo, "ranking": list(env.ultimo_ranking),
            "trajetoria": list(env.trajetoria),
        })
    return env, corridas


def tela_final(tela, fonte, env):
    motivo = "FALIU" if env.saldo <= 0 else "SESSÃO CONCLUÍDA"
    cor = (200, 40, 40) if env.saldo <= 0 else (40, 140, 60)
    tela.fill((20, 20, 20))
    tela.blit(fonte.render(motivo, True, cor), (LARGURA // 2 - 80, ALTURA // 2 - 40))
    tela.blit(fonte.render(f"saldo final: {env.saldo:.2f}  (inicial: {env.saldo_inicial})",
                           True, (255, 255, 255)), (LARGURA // 2 - 170, ALTURA // 2))
    pygame.display.flip()


def main():
    pygame.init()
    tela = pygame.display.set_mode((LARGURA, ALTURA))
    pygame.display.set_caption("Corrida de cavalos com IA")
    fonte = carregar_fonte(16)
    fonte_titulo = carregar_fonte(8)
    relogio = pygame.time.Clock()

    rede = carregar_rede()
    env, corridas = coletar_corridas(rede)
    nomes = env.nome_do_cavalos
    faixa_h = 80

    for c in corridas:
        maior = max(c["trajetoria"][-1].values())
        for quadro in range(QUADROS_POR_CORRIDA):
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if ev.type == pygame.KEYDOWN:
                    if ev.key == pygame.K_UP:
                        AJUSTE["passo"] += 1          # setas cima/baixo: espaço entre linhas
                    elif ev.key == pygame.K_DOWN:
                        AJUSTE["passo"] -= 1
                    elif ev.key == pygame.K_RIGHT:
                        AJUSTE["topo"] += 1           # setas esquerda/direita: posição vertical do texto
                    elif ev.key == pygame.K_LEFT:
                        AJUSTE["topo"] -= 1
                    print(AJUSTE)                     # mostra os valores no terminal para anotar
            
            t = quadro / (QUADROS_POR_CORRIDA - 1)
            desenhar_pista(tela, fonte, quadro)
            passo = int(t * (len(c["trajetoria"]) - 1))
            
            for i, nome in enumerate(nomes):
                x = PISTA_X0 + 10 + (c["trajetoria"][passo][nome] / maior) * (PISTA_X1 - PISTA_X0 - 60)
                y = 60 + i * faixa_h + faixa_h // 2
                desenhar_cavalo(tela, x, y, i, nome in c["afetados"], quadro, c["evento"])
                tela.blit(fonte.render(nome.replace("Cavalo ", ""), True, (255, 255, 255)), (6, y - 8))

            tabela_painel(tela, fonte_titulo, fonte, PAINEL_X, 20, 669, [
                ("Corrida", f"{c['num']} de {config.N_CORRIDAS}"),
                ("Evento", c["evento"].replace("_", " ")),
                ("Escolheu", c["escolhido"].replace("Cavalo ", "")),
                ("Fração", f"{c['fracao']:.0%}"),
                ("Saldo", f"{c['antes']:.2f} -> {c['depois']:.2f}"),
                ("Vencedor", c["ranking"][0].replace("Cavalo ", "")),
            ])

            pygame.display.flip()
            relogio.tick(FPS)
        pygame.time.wait(700)

    tela_final(tela, fonte, env)
    esperar_fechar()


def esperar_fechar():
    while True:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                return
        pygame.time.wait(100)


if __name__ == "__main__":
    main()