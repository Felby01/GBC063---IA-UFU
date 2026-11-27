# efeitos.py
# Efeitos visuais dos eventos. Cada função desenha em volta do cavalo afetado.
import math
import random
import pygame

CORES = {
    "velocidade_aumentada": (80, 170, 255),
    "lentidao": (150, 150, 150),
    "odd_aumentada": (255, 210, 60),
    "odd_reduzida": (170, 130, 40),
    "vigor_divino": (255, 255, 255),
    "cansaco": (90, 60, 60),
}


def desenhar_efeito(tela, evento, x, y, quadro):
    """Desenha o efeito do evento perto do cavalo em (x, y). quadro = contador da animação."""
    if evento == "velocidade_aumentada":
        _rastro(tela, x, y, quadro, CORES[evento])
    elif evento == "lentidao":
        _nevoa(tela, x, y, quadro, CORES[evento])
    elif evento == "odd_aumentada":
        _moedas(tela, x, y, quadro, CORES[evento], subindo=True)
    elif evento == "odd_reduzida":
        _moedas(tela, x, y, quadro, CORES[evento], subindo=False)
    elif evento == "vigor_divino":
        _aura(tela, x, y, quadro, CORES[evento])
    elif evento == "cansaco":
        _gotas(tela, x, y, quadro, CORES[evento])


def _rastro(tela, x, y, quadro, cor):
    # pontinhos que saem para trás do cavalo
    for i in range(6):
        px = x - 10 - (quadro * 3 + i * 12) % 60
        py = y + 6 + math.sin((quadro + i) * 0.5) * 3
        pygame.draw.circle(tela, cor, (int(px), int(py)), 3)


def _nevoa(tela, x, y, quadro, cor):
    # círculos cinzas semitransparentes atrás e embaixo
    superficie = pygame.Surface((90, 40), pygame.SRCALPHA)
    for i in range(3):
        raio = 10 + (quadro // 2 + i * 5) % 8
        pygame.draw.circle(superficie, (*cor, 90), (20 + i * 25, 25), raio)
    tela.blit(superficie, (x - 50, y + 10))


def _moedas(tela, x, y, quadro, cor, subindo):
    # moedas pequenas que sobem (ou caem) ao lado do cavalo
    for i in range(3):
        deslocamento = (quadro * 2 + i * 15) % 40
        py = y - 30 - deslocamento if subindo else y - 70 + deslocamento
        pygame.draw.circle(tela, cor, (int(x) + 60 + i * 10, int(py)), 5)
        pygame.draw.circle(tela, (255, 255, 200), (int(x) + 60 + i * 10, int(py)), 2)


def _aura(tela, x, y, quadro, cor):
    # anel branco que pulsa em volta do cavalo
    raio = 60 + int(math.sin(quadro * 0.2) * 6)
    superficie = pygame.Surface((raio * 2, raio * 2), pygame.SRCALPHA)
    pygame.draw.circle(superficie, (*cor, 80), (raio, raio), raio, 4)
    tela.blit(superficie, (x - raio + 40, y - raio - 10))


def _gotas(tela, x, y, quadro, cor):
    # gotas caindo da cabeça/corpo
    for i in range(3):
        py = y - 40 + (quadro * 2 + i * 12) % 40
        pygame.draw.circle(tela, (120, 180, 255), (int(x) + 40 + i * 6, int(py)), 3)