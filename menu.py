# menu.py
import os
import subprocess
import sys

import pygame

import config

LARGURA, ALTURA = 1100, 600
CAMINHO_CHECKPOINT = os.path.join(config.PASTA_RESULTADOS, config.ARQUIVO_CHECKPOINT)

BOTOES = ["Assistir corrida", "Treinar", "Sair"]


def desenhar_menu(tela, fonte_titulo, fonte, selecionado, mensagem):
    tela.fill((34, 110, 52))
    titulo = fonte_titulo.render("Corrida de Cavalos com IA", True, (255, 255, 255))
    tela.blit(titulo, (LARGURA // 2 - titulo.get_width() // 2, 120))

    for i, texto in enumerate(BOTOES):
        y = 260 + i * 80
        cor_fundo = (232, 180, 0) if i == selecionado else (245, 241, 232)
        pygame.draw.rect(tela, cor_fundo, (LARGURA // 2 - 180, y, 360, 56), border_radius=8)
        rotulo = fonte.render(texto, True, (30, 30, 30))
        tela.blit(rotulo, (LARGURA // 2 - rotulo.get_width() // 2, y + 16))

    if mensagem:
        aviso = fonte.render(mensagem, True, (255, 255, 255))
        tela.blit(aviso, (LARGURA // 2 - aviso.get_width() // 2, ALTURA - 60))

    pygame.display.flip()


def abrir_treino():
    # roda o treino em outro processo: o progresso aparece no terminal
    subprocess.run([sys.executable, "agente.py"])
    return "Treino terminado. Veja o terminal para o resultado."


def assistir():
    if not os.path.exists(CAMINHO_CHECKPOINT):
        return "Ainda não há treino salvo. Escolha Treinar primeiro."
    subprocess.Popen([sys.executable, "pista.py"])
    return "Corrida aberta em outra janela."


def main():
    pygame.init()
    tela = pygame.display.set_mode((LARGURA, ALTURA))
    pygame.display.set_caption("Corrida de Cavalos com IA")
    fonte_titulo = pygame.font.SysFont("arial", 44, bold=True)
    fonte = pygame.font.SysFont("arial", 22)
    relogio = pygame.time.Clock()

    selecionado, mensagem = 0, ""
    while True:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                return
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_DOWN:
                    selecionado = (selecionado + 1) % len(BOTOES)
                elif ev.key == pygame.K_UP:
                    selecionado = (selecionado - 1) % len(BOTOES)
                elif ev.key == pygame.K_RETURN:
                    if selecionado == 0:
                        mensagem = assistir()
                    elif selecionado == 1:
                        mensagem = "Treinando no terminal... a janela pode parar de responder."
                        desenhar_menu(tela, fonte_titulo, fonte, selecionado, mensagem)
                        mensagem = abrir_treino()
                    else:
                        pygame.quit()
                        return
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                for i in range(len(BOTOES)):
                    y = 260 + i * 80
                    if LARGURA // 2 - 180 <= ev.pos[0] <= LARGURA // 2 + 180 and y <= ev.pos[1] <= y + 56:
                        selecionado = i
                        if i == 0:
                            mensagem = assistir()
                        elif i == 1:
                            mensagem = "Treinando no terminal..."
                            desenhar_menu(tela, fonte_titulo, fonte, selecionado, mensagem)
                            mensagem = abrir_treino()
                        else:
                            pygame.quit()
                            return

        desenhar_menu(tela, fonte_titulo, fonte, selecionado, mensagem)
        relogio.tick(30)


if __name__ == "__main__":
    main()