
import argparse
import json
import os
import traceback
from pathlib import Path

import config
import agente


RAIZ = Path(__file__).resolve().parent


def salvar_status(caminho, dados):
    temporario = caminho.with_suffix(".tmp")

    temporario.write_text(
        json.dumps(dados, ensure_ascii=False),
        encoding="utf-8"
    )

    os.replace(temporario, caminho)


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--sessoes", type=int, required=True)
    parser.add_argument("--run-id", required=True)

    args = parser.parse_args()

    # MESMO CHECKPOINT UTILIZADO PELO TREINAMENTO ORIGINAL
    checkpoint = (
        RAIZ / config.PASTA_RESULTADOS /
        config.ARQUIVO_CHECKPOINT
    )

    # Apenas os registros desta execução ficam separados.
    pasta_execucao = (
        RAIZ / "resultados" / "interface" /
        "execucoes" / args.run_id
    )

    pasta_execucao.mkdir(parents=True, exist_ok=True)
    checkpoint.parent.mkdir(parents=True, exist_ok=True)

    status = pasta_execucao / "status.json"

    config.SALVAR_A_CADA = 50

    salvar_status(status, {
        "estado": "iniciando",
        "agente": "DQN",
        "sessoes_solicitadas": args.sessoes
    })

    
    def atualizar_progresso(
        concluidas, total, saldo, media, epsilon
    ):
        inicio_execucao = total - args.sessoes

        salvar_status(status, {
            "estado": "treinando",
            "agente": "DQN",
            "total": args.sessoes,
            "concluidas": concluidas - inicio_execucao,
            "sessoes_acumuladas": concluidas,
            "saldo": saldo,
            "media": media,
            "epsilon": epsilon
        })

    try:
        rede, saldos = agente.treinar(
            n_sessoes=args.sessoes,
            caminho_checkpoint=str(checkpoint),
            retomar=True,
            callback=atualizar_progresso
        )

        salvar_status(status, {
            "estado": "concluido",
            "agente": "DQN",
            "sessoes_acumuladas": len(saldos),
            "sessoes_solicitadas": args.sessoes,
            "saldo_final": saldos[-1] if saldos else 0
        })

        # Registro complementar da execução.
        historico = {
            "agente": "DQN",
            "sessoes_acumuladas": len(saldos),
            "saldos": saldos
        }

        (pasta_execucao / "historico.json").write_text(
            json.dumps(historico, ensure_ascii=False),
            encoding="utf-8"
        )

    except Exception as erro:
        salvar_status(status, {
            "estado": "erro",
            "mensagem": str(erro),
            "detalhes": traceback.format_exc()
        })

        raise


if __name__ == "__main__":
    main()
