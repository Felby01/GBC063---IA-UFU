# assets.py
# Coloque seus arquivos na pasta assets/ com estes nomes. Se faltar um, usa a reserva.
import os
import pygame

PASTA = "assets"
LARGURA, ALTURA = 1100, 600
CORES_CAVALOS = [(42, 111, 219), (46, 158, 79), (214, 59, 59),
                 (232, 180, 0), (138, 75, 214), (235, 235, 235)]
_cache = {}

def fonte(tamanho):
    """Fonte pixel art da pasta assets (PressStart2P-Regular.ttf). Se não existir, usa Arial."""
    caminho = _caminho("PressStart2P-Regular.ttf")
    if os.path.exists(caminho):
        return pygame.font.Font(caminho, tamanho)
    return pygame.font.SysFont("arial", tamanho)


def _caminho(nome):
    return os.path.join(PASTA, nome)


def imagem(nome, tamanho=None):
    """Carrega uma imagem da pasta assets. Devolve None se não existir."""
    chave = (nome, tamanho)
    if chave in _cache:
        return _cache[chave]
    if not os.path.exists(_caminho(nome)):
        _cache[chave] = None
        return None
    img = pygame.image.load(_caminho(nome)).convert_alpha()
    if tamanho:
        img = pygame.transform.scale(img, tamanho)
    _cache[chave] = img
    return img


def fundo(nome):
    """Fundo da tela inteira. Se não houver arquivo, devolve None (usa cor sólida)."""
    return imagem(nome, (LARGURA, ALTURA))


def cavalo(indice):
    """Sprite do cavalo i. Se não houver arquivo, devolve um quadrado colorido."""
    img = imagem(f"cavalo_{indice}.png")
    if img is None:
        img = pygame.Surface((48, 32), pygame.SRCALPHA)
        pygame.draw.ellipse(img, CORES_CAVALOS[indice % len(CORES_CAVALOS)], (0, 6, 48, 24))
    return img


def galope(indice, frame):
    """Quadro do galope do cavalo i. Usa a tira galope_cavalo_i.png (6 quadros de 100x100).
    Se não houver arquivo, usa o sprite de reserva."""
    tira = imagem(f"galope_cavalo_{indice}.png")
    if tira is None:
        return cavalo(indice)
    n = tira.get_width() // 100
    x = (frame % n) * 100
    return tira.subsurface((x, 0, 100, 100))

def som(nome):
    """Toca um som se existir. Sem arquivo, não faz nada."""
    caminho = _caminho(nome)
    if os.path.exists(caminho):
        pygame.mixer.Sound(caminho).play()