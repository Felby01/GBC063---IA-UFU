# sprites.py
# Pixel art: cada letra é uma cor da paleta. '.' é transparente.
# Para mudar o desenho, edite as matrizes. Para mudar cores, edite as paletas.

FRAME_A = [
    "................................",
    "...........KKKK.................",
    "..........KMMMMK................",
    "..........KMMMMMK...KKKK........",
    ".........KMMMMMMKKKKMMMMK.......",
    "........KKMMMMMMMMMMMMMMMK......",
    ".......KBBBBBBBBBBBBBBBBBK......",
    "......KBBBBBBBBBBBBBBBBBBK......",
    "..KKKKBBBBBBBBBBBBBBBBBBBK......",
    ".KBBBBBBBBBBBBBBBBBBBBBBBK......",
    "KBBBBBBBBBBBBBBBBBBBBBBBBBK.....",
    "KBBBBBBBBBBBBBBBBBBBBBBBBBK.....",
    ".KBBBBBBBBBBBBBBBBBBBBBBBK......",
    "..KBBBBBBBBBBBBBBBBBBBBBK.......",
    "...KBKBBKK....KBBKK.KBBK........",
    "...KBKBBK......KBBK...KBBK......",
    "...KBKBK.........KBK...KBK......",
    "...KKKK...........KKK...KK......",
]

FRAME_B = [
    "................................",
    "...........KKKK.................",
    "..........KMMMMK................",
    "..........KMMMMMK...KKKK........",
    ".........KMMMMMMKKKKMMMMK.......",
    "........KKMMMMMMMMMMMMMMMK......",
    ".......KBBBBBBBBBBBBBBBBBK......",
    "......KBBBBBBBBBBBBBBBBBBK......",
    "..KKKKBBBBBBBBBBBBBBBBBBBK......",
    ".KBBBBBBBBBBBBBBBBBBBBBBBK......",
    "KBBBBBBBBBBBBBBBBBBBBBBBBBK.....",
    "KBBBBBBBBBBBBBBBBBBBBBBBBBK.....",
    ".KBBBBBBBBBBBBBBBBBBBBBBBK......",
    "..KBBBBBBBBBBBBBBBBBBBBBK.......",
    "....KBBKK.....KBBBKK..KBBK......",
    "...KBBK.......KBBK.....KBBK.....",
    "..KBK..........KBK......KK......",
    "..KKK...........KKK.............",
]

# paleta base: K = contorno, B = pelagem, M = crina, C = cela, P = pelo claro (detalhe)
# cada cavalo sobrescreve essas cores, assim cada um tem pelagem e cela diferentes
PALETA_PADRAO = {"K": (20, 12, 8), "B": (196, 136, 84), "M": (92, 52, 28),
                 "C": (200, 40, 40), "P": (230, 190, 130), ".": None}


def paleta_cavalo(pelagem, crina, cela, detalhe):
    p = dict(PALETA_PADRAO)
    p["B"], p["M"], p["C"], p["P"] = pelagem, crina, cela, detalhe
    return p


# um estilo de cavalo para cada posição: cores e "pelo" diferentes
CAVALOS = [
    paleta_cavalo((42, 111, 219), (20, 40, 90), (240, 240, 240), (120, 170, 255)),   # azul
    paleta_cavalo((46, 158, 79), (20, 70, 35), (250, 210, 60), (150, 230, 160)),     # verde
    paleta_cavalo((214, 59, 59), (90, 20, 20), (255, 255, 255), (255, 170, 170)),    # vermelho
    paleta_cavalo((232, 180, 0), (120, 80, 0), (60, 60, 60), (255, 240, 150)),       # amarelo
    paleta_cavalo((138, 75, 214), (60, 20, 100), (255, 200, 60), (210, 170, 255)),   # roxo
    paleta_cavalo((235, 235, 235), (120, 120, 120), (30, 90, 200), (255, 255, 255)), # branco
]


def desenhar_sprite(superficie, pygame, matriz, paleta, x, y, escala=3):
    # desenha a matriz de pixels na superfície, cada pixel vira um quadrado de 'escala'
    for linha, texto in enumerate(matriz):
        for coluna, letra in enumerate(texto):
            cor = paleta.get(letra)
            if cor is None:
                continue
            pygame.draw.rect(superficie, cor,
                             (x + coluna * escala, y + linha * escala, escala, escala))


def frame_do_cavalo(instante):
    # alterna entre os dois frames: é isso que dá o efeito de galope
    return FRAME_A if int(instante) % 2 == 0 else FRAME_B