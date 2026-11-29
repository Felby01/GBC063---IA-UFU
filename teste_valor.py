# teste_valor.py
from collections import defaultdict
from ambiente import Corrida_Env

env = Corrida_Env()
soma = defaultdict(float)
conta = defaultdict(int)

for _ in range(5000):
    env.reset()
    for _ in range(env.n_corridas):
        evento = env.evento_atual
        afetados = list(env.afetados)

        # mesmo efeito do step(): cansaço aplicado antes da corrida
        if evento == "cansaco":
            for c in env.cavalos:
                if c["nome"] in afetados:
                    c["cansaco"] += env.rnd_eve["cansaco"]

        ranking = env.correr()          # UMA corrida para todos os cavalos
        vencedor = ranking[0]

        for c in env.cavalos:
            odd = env.odd_da_corrida(c)
            ret = odd if c["nome"] == vencedor else 0.0
            # "tudo": o que o agente experimenta ao apostar sem saber quem é afetado
            soma[(evento, "tudo")] += ret
            conta[(evento, "tudo")] += 1
            grupo = "afetado" if c["nome"] in afetados else "nao afetado"
            soma[(evento, grupo)] += ret
            conta[(evento, grupo)] += 1

        env.atualizar_fadiga()
        env.corrida_atual += 1
        if env.corrida_atual < env.n_corridas:
            env.sortear_corrida()

print("retorno médio por real apostado (acima de 1 = vantagem):")
for chave in sorted(soma):
    print(f"  {chave[0]:<22} {chave[1]:<14}: {soma[chave] / conta[chave]:.3f}")