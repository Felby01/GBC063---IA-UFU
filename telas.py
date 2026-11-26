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


def tabela_anuncio(tela, fonte_titulo, fonte, x, y, largura, linhas):
    """Tabela estilo cartaz: fundo colorido, borda grossa e cabeçalho em destaque."""
    pygame.draw.rect(tela, (200, 30, 40), (x - 6, y - 6, largura + 12, 60 + len(linhas) * 34 + 12), border_radius=12)
    pygame.draw.rect(tela, (255, 220, 40), (x, y, largura, 52), border_radius=8)
    titulo = fonte_titulo.render("RESULTADOS", True, (200, 30, 40))
    tela.blit(titulo, (x + largura // 2 - titulo.get_width() // 2, y + 8))
    yy = y + 62
    for i, (rotulo, valor) in enumerate(linhas):
        cor = (255, 255, 255) if i % 2 == 0 else (255, 240, 230)
        pygame.draw.rect(tela, cor, (x, yy, largura, 30))
        tela.blit(fonte.render(rotulo, True, (120, 20, 30)), (x + 12, yy + 5))
        v = fonte.render(valor, True, (30, 30, 30))
        tela.blit(v, (x + largura - v.get_width() - 12, yy + 5))
        yy += 34