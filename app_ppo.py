# app_ppo.py
# Ponto de entrada do PPO: menu, corrida e tela final, na mesma janela.
# Rode com: python3 app_ppo.py
import os
import sys

import pygame
from stable_baselines3 import PPO

import config
from ambiente import Corrida_Env
from agente import decodificar
from assets import fundo, fonte as carregar_fonte
from pista import (LARGURA, ALTURA, PISTA_X0, PISTA_X1, PAINEL_X,
                   desenhar_pista, desenhar_cavalo)
from telas import tabela_painel, AJUSTE
from ppo import CorridaGym

FPS = 45
QUADROS_POR_CORRIDA = 120
PAUSA_ENTRE_CORRIDAS = 40

MENU, CORRIDA, FINAL = "menu", "corrida", "final"
CAMINHO_MODELO = os.path.join(config.PASTA_RESULTADOS, "ppo_corrida")


def sair():
    pygame.quit()
    sys.exit()


def retangulos(n, y0=280):
    return [pygame.Rect(LARGURA // 2 - 170, y0 + i * 72, 340, 56) for i in range(n)]


def desenhar_botoes(tela, fonte, opcoes, sel, rects):
    for i, (texto, r) in enumerate(zip(opcoes, rects)):
        cor = (232, 180, 0) if i == sel else (245, 241, 232)
        pygame.draw.rect(tela, cor, r, border_radius=8)
        rot = fonte.render(texto, True, (30, 30, 30))
        tela.blit(rot, (r.centerx - rot.get_width() // 2, r.y + 18))


def texto_centro(tela, fonte, texto, y, cor=(255, 255, 255)):
    rot = fonte.render(texto, True, cor)
    tela.blit(rot, (LARGURA // 2 - rot.get_width() // 2, y))


def ler_escolha(eventos, sel, rects):
    escolhido = None
    for ev in eventos:
        if ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_UP:
                sel = (sel - 1) % len(rects)
            elif ev.key == pygame.K_DOWN:
                sel = (sel + 1) % len(rects)
            elif ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                escolhido = sel
        elif ev.type == pygame.MOUSEMOTION:
            for i, r in enumerate(rects):
                if r.collidepoint(ev.pos):
                    sel = i
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            for i, r in enumerate(rects):
                if r.collidepoint(ev.pos):
                    escolhido = i
    return sel, escolhido


def tela_menu(tela, f_titulo, f_botao, f_corpo, sel, aviso):
    bg = fundo("fundo_menu.png")
    if bg is not None:
        tela.blit(bg, (0, 0))
    else:
        tela.fill((34, 110, 52))
    texto_centro(tela, f_titulo, "CORRIDA DE CAVALOS COM IA (PPO)", 120)
    desenhar_botoes(tela, f_botao, ["Iniciar", "Sair"], sel, retangulos(2))
    if aviso:
        texto_centro(tela, f_corpo, aviso, ALTURA - 60)


def tela_carregando(tela, f_corpo):
    tela.fill((20, 20, 20))
    texto_centro(tela, f_corpo, "Preparando a sessao...", ALTURA // 2)
    pygame.display.flip()


def desenhar_corrida(tela, f_corpo, f_titulo, env, c, quadro):
    t = quadro / (QUADROS_POR_CORRIDA - 1)
    passo = int(t * (len(c["trajetoria"]) - 1))
    maior = max(c["trajetoria"][-1].values())
    desenhar_pista(tela, f_corpo, quadro)
    for i, nome in enumerate(env.nome_do_cavalos):
        x = PISTA_X0 + 10 + (c["trajetoria"][passo][nome] / maior) * (PISTA_X1 - PISTA_X0 - 60)
        y = 60 + i * 80 + 40
        desenhar_cavalo(tela, x, y, i, nome in c["afetados"], quadro, c["evento"])
        tela.blit(f_corpo.render(nome.replace("Cavalo ", ""), True, (255, 255, 255)), (6, y - 8))
    tabela_painel(tela, f_titulo, f_corpo, PAINEL_X, 20, 669, [
        ("Corrida", f"{c['num']} de {config.N_CORRIDAS}"),
        ("Evento", c["evento"].replace("_", " ")),
        ("Escolheu", c["escolhido"].replace("Cavalo ", "")),
        ("Fração", f"{c['fracao']:.0%}"),
        ("Saldo", f"{c['antes']:.2f} -> {c['depois']:.2f}"),
        ("Vencedor", c["ranking"][0].replace("Cavalo ", "")),
    ])


def tela_final(tela, f_titulo, f_botao, f_corpo, env, sel):
    tela.fill((20, 20, 20))
    faliu = env.saldo <= 0
    texto_centro(tela, f_titulo, "FALIU" if faliu else "SESSAO CONCLUIDA", 120,
                 (220, 60, 60) if faliu else (120, 230, 140))
    texto_centro(tela, f_corpo, f"saldo inicial: {env.saldo_inicial:.2f}", 210)
    texto_centro(tela, f_corpo, f"saldo final: {env.saldo:.2f}", 240)
    desenhar_botoes(tela, f_botao, ["Voltar ao menu", "Recomecar", "Sair"], sel, retangulos(3))


def carregar_modelo(modelo_cache):
    # mesmo carregamento do ppo.py, mas só uma vez por execução
    if modelo_cache is not None:
        return modelo_cache
    if not os.path.exists(CAMINHO_MODELO + ".zip"):
        return None
    return PPO.load(CAMINHO_MODELO, env=CorridaGym())


def coletar_corridas_ppo(modelo):
    # mesmo ciclo do coletar_corridas do pista.py, mas a ação vem do PPO
    env = Corrida_Env()
    env.reset()
    corridas = []
    done = False
    while not done:
        acao, _ = modelo.predict(env.estado().numpy(), deterministic=True)
        cavalo, fracao, ordem = decodificar(int(acao), env)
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


def iniciar_sessao(modelo_cache, tela, f_corpo):
    tela_carregando(tela, f_corpo)
    modelo = carregar_modelo(modelo_cache)
    if modelo is None:
        return None, None, [], "Sem treino PPO salvo. Rode: python3 ppo.py"
    env, corridas = coletar_corridas_ppo(modelo)
    return modelo, env, corridas, ""


def main():
    pygame.init()
    tela = pygame.display.set_mode((LARGURA, ALTURA))
    pygame.display.set_caption("Corrida de cavalos com IA - PPO")
    relogio = pygame.time.Clock()
    f_titulo = carregar_fonte(24)
    f_botao = carregar_fonte(16)
    f_corpo = carregar_fonte(16)

    estado, sel, aviso = MENU, 0, ""
    modelo, env, corridas = None, None, []
    idx = quadro = pausa = 0

    while True:
        eventos = pygame.event.get()
        for ev in eventos:
            if ev.type == pygame.QUIT:
                sair()
            if estado == CORRIDA and ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    estado, sel = MENU, 0
                elif ev.key == pygame.K_UP:
                    AJUSTE["passo"] += 1
                elif ev.key == pygame.K_DOWN:
                    AJUSTE["passo"] -= 1
                elif ev.key == pygame.K_RIGHT:
                    AJUSTE["topo"] += 1
                elif ev.key == pygame.K_LEFT:
                    AJUSTE["topo"] -= 1

        if estado == MENU:
            tela_menu(tela, f_titulo, f_botao, f_corpo, sel, aviso)
            sel, escolhido = ler_escolha(eventos, sel, retangulos(2))
            if escolhido == 0:
                modelo, env, corridas, aviso = iniciar_sessao(modelo, tela, f_corpo)
                if corridas:
                    estado, idx, quadro, pausa, sel = CORRIDA, 0, 0, 0, 0
            elif escolhido == 1:
                sair()

        elif estado == CORRIDA:
            desenhar_corrida(tela, f_corpo, f_titulo, env, corridas[idx], quadro)
            if quadro < QUADROS_POR_CORRIDA - 1:
                quadro += 1
            else:
                pausa += 1
                ultima = idx + 1 >= len(corridas)
                if ultima or pausa >= PAUSA_ENTRE_CORRIDAS:
                    pausa, quadro = 0, 0
                    idx += 1
                    if ultima:
                        estado, sel = FINAL, 0

        elif estado == FINAL:
            tela_final(tela, f_titulo, f_botao, f_corpo, env, sel)
            sel, escolhido = ler_escolha(eventos, sel, retangulos(3))
            if escolhido == 0:
                estado, sel, aviso = MENU, 0, ""
            elif escolhido == 1:
                modelo, env, corridas, aviso = iniciar_sessao(modelo, tela, f_corpo)
                if corridas:
                    estado, idx, quadro, pausa, sel = CORRIDA, 0, 0, 0, 0
                else:
                    estado, sel = MENU, 0
            elif escolhido == 2:
                sair()

        pygame.display.flip()
        relogio.tick(FPS)


if __name__ == "__main__":
    main()