# telas.py
import os
import time

import pygame

import config

LARGURA, ALTURA = 1100, 600
PASTA_ASSETS = "assets"


def carregar_fundo():
    caminho = os.path.join(PASTA_ASSETS, "fundo.png")
    if os.path.exists(caminho):
        return pygame.transform.scale(pygame.image.load(caminho).convert(), (LARGURA, ALTURA))
    return None  # sem imagem: usa cor sólida


def tocar_som(nome):
    # toca um som se o arquivo existir; se não, não faz nada
    caminho = os.path.join(PASTA_ASSETS, nome)
    if os.path.exists(caminho):
        pygame.mixer.Sound(caminho).play()


def terminal_treino(tela, fonte, relogio, linhas_checkpoint):
    """Animação de terminal fictício. Mostra linhas de treino digitadas uma a uma.
    linhas_checkpoint: lista de strings já prontas (ex.: vindas do checkpoint)."""
    tela.fill((10, 10, 10))
    texto_cabecalho = fonte.render("treinando agente DQN...", True, (120, 255, 120))
    tela.blit(texto_cabecalho, (30, 20))
    y = 60
    for linha in linhas_checkpoint:
        # efeito de digitação: revela a linha caractere a caractere
        for k in range(1, len(linha) + 1):
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit()
                    raise SystemExit
            pygame.draw.rect(tela, (10, 10, 10), (30, y, LARGURA - 60, 24))
            tela.blit(fonte.render(linha[:k] + "_", True, (120, 255, 120)), (30, y))
            pygame.display.flip()
            relogio.tick(120)
        y += 26
        if y > ALTURA - 40:
            tela.fill((10, 10, 10))
            y = 60
        time.sleep(0.08)


# telas.py (substitui tabela_anuncio)
import pygame
from assets import imagem

# área útil do miolo de madeira dentro do painel.png (medido na imagem original)
MIOLO = (118, 105, 440, 160)   # x, y, largura, altura no painel original (669x373)


# quanto o painel de baixo sobe em cima do de cima (em pixels da arte original).
# aumente se sobrar faixa entre os dois; diminua se as bordas se cruzarem
SOBREPOSICAO = 40

# offset vertical do painel de baixo, em pixels da arte original (669x373)
# o topo da moldura de baixo está em y=12; a barra de baixo do de cima termina em y=349
ENCOSTO_Y = 337

# miolo de madeira do painel de baixo, na arte original
# miolo de madeira do painel.png (arte original 669x373)
MIOLO_X, MIOLO_Y, MIOLO_W, MIOLO_H = 118, 105, 440, 160

# valores de ajuste: mexa com as setas do teclado no pista.py
AJUSTE = {'passo': 25, 'topo': 9, 'margem_x': 14, 'tam_fonte': 8}


def tabela_painel(tela, fonte_titulo, fonte, x, y, largura, linhas):
    escala = largura / 669
    altura = int(373 * escala)
    painel = imagem("painel.png")
    if painel is not None:
        tela.blit(pygame.transform.scale(painel, (largura, altura)), (x, y))

    mx = x + int(MIOLO_X * escala)
    my = y + int(MIOLO_Y * escala)
    mw = int(MIOLO_W * escala)

    yy = my + AJUSTE["topo"]
    for rotulo, valor in linhas:
        for dx, dy, cor in [(1, 1, (30, 15, 5)), (0, 0, (255, 240, 200))]:
            tela.blit(fonte.render(rotulo, True, cor), (mx + AJUSTE["margem_x"] + dx, yy + dy))
            v = fonte.render(valor, True, (255, 255, 255) if cor == (255, 240, 200) else cor)
            tela.blit(v, (mx + mw - v.get_width() - AJUSTE["margem_x"] + dx, yy + dy))
        yy += AJUSTE["passo"]