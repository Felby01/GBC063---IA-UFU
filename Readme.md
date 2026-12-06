# Simulação de Corrida de Cavalos com Inteligência Artificial

Projeto da disciplina de Inteligência Artificial. Um **apostador artificial** aprende, por aprendizado por reforço, a administrar o próprio saldo em uma sessão de corridas de cavalos.

![Demonstração do DQN](SIM_DQN.gif)

---

## Sobre o projeto

Em cada sessão, o agente começa com **100** de saldo e participa de **15 corridas**. Em cada corrida, ele decide:

- **em qual cavalo apostar** (6 opções),
- **quanto apostar** (de 0% a 100% do saldo),
- **um palpite de pódio**, com o cavalo apostado sempre em 1º lugar.

O objetivo é terminar a sessão com mais saldo do que começou.

### Regras do jogo

- **Cavalos:** 6 cavalos, cada um com velocidade máxima, aceleração e vigor sorteados no início da sessão. A força de cada um define a odd: quanto mais fraco, maior o pagamento.
- **Cansaço e desgaste:** o cansaço sobe a cada corrida e recupera parte dele; o desgaste só aumenta. Cavalos com mais vigor sofrem menos.
- **Eventos:** antes de cada corrida, um evento é sorteado (velocidade aumentada, lentidão, cansaço, fôlego divino, odd aumentada ou odd reduzida). Ele afeta metade dos cavalos.
- **O que o agente vê:** os atributos, o cansaço, o desgaste, as odds, o saldo, o número da corrida e o evento atual.
- **O que o agente não vê:** quais cavalos serão afetados pelo evento.

### Por que o jogo é vencível

Medimos, por simulação, o retorno médio de apostar em cada situação. A média geral fica perto de 0,94, ou seja, a casa tem margem. Mas, em três eventos (**lentidão**, **cansaço** e **velocidade aumentada**), o retorno sobe para cerca de 1,3. Existe, portanto, uma vantagem que depende de saber **quando** apostar, e é isso que os agentes precisam aprender.

---

## Agentes

| Agente | Descrição |
|---|---|
| **Aleatório** | Escolhe ações ao acaso. Serve de linha de base. |
| **DQN** | Rede neural que estima o valor de cada ação. Usa memória de experiências e rede alvo. |
| **PPO** | Aprende diretamente a probabilidade de escolher cada ação, com atualizações limitadas (clipping). |

---

## Resultados

Cada agente foi avaliado em **2.000 sessões** de 15 corridas.

| Agente | Mediana do saldo final | Sessões acima de 100 |
|---|---|---|
| Aleatório | 0,00 | 1,3% |
| DQN (55 mil sessões de treino) | 86,81 | 23,5% |
| PPO (750 mil passos de treino) | 89,94 | 27,1% |

![Comparação dos agentes](graficos/comparacao_tres.png)

**Leitura:** a mediana é a medida mais honesta, porque a média é puxada por poucas sessões de ganho enorme. Os dois agentes de aprendizado por reforço superam o aleatório com folga. O PPO fica levemente à frente, mas a diferença é pequena e não é conclusiva. Nenhum dos dois, na mediana, termina com lucro.

---

### Aprendizado do DQN

![Aprendizado do DQN](graficos/aprendizado_dqn.png)

A média móvel fica em volta do saldo inicial durante todo o treino. Os picos altos são sessões de sorte com aposta grande.

### Aprendizado do PPO

![Aprendizado do PPO](graficos/aprendizado_ppo.png)

---

## Demonstrações

### DQN

Uma sessão jogada pelo agente DQN já treinado, com o evento, os cavalos afetados, a aposta e o saldo de cada corrida.

![Sessão do DQN](SIM_DQN.gif)

Para abrir: `python3 app.py`

### PPO

Uma sessão jogada pelo agente PPO já treinado, na mesma interface.

![Sessão do PPO](SIM-PPO.gif)

Para abrir: `python3 app_ppo.py`

---

## Como executar

### 1. Preparar o ambiente

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Treinar

```bash
python3 agente.py    # DQN (salva resultados/checkpoint_dqn.pt)
python3 ppo.py       # PPO (salva resultados/ppo_corrida.zip)
```

O treino é retomado automaticamente se o checkpoint já existir. Os números de sessões ficam em `config.py`.

### 3. Comparar

```bash
python3 comparar.py  # gera aprendizado_dqn.png e comparacao_tres.png
```

### 4. Assistir

```bash
python3 app.py       # sessão jogada pelo DQN
python3 app_ppo.py   # sessão jogada pelo PPO
```

No menu, use as setas e Enter. Durante a corrida, **ESC** volta ao menu.

---

## Configuração

Os principais parâmetros ficam em `config.py`:

| Parâmetro | O que controla |
|---|---|
| `N_CORRIDAS` | corridas por sessão (padrão 15) |
| `N_SESSOES_TREINO` | sessões a treinar nesta execução |
| `N_SESSOES_AVALIACAO` | sessões usadas na comparação final |
| `MARGEM_CASA` | margem da casa sobre a odd justa |
| `GAMMA`, `LR`, `EPS_FIM` | hiperparâmetros do DQN |

---

## Limitações

- A mediana dos dois agentes ainda fica abaixo do saldo inicial: eles limitam o prejuízo, mas não lucram de forma típica.
- O agente ainda não aprendeu a dimensionar bem a aposta; a maioria das frações escolhidas é alta.
- A corrida é decidida por uma simulação de passos com sorte; a animação mostra essa trajetória normalizada pelo líder.

---

## Próximos passos

- Testar frações menores de aposta.
- Diagnosticar a distribuição das ações escolhidas, para descartar colapso.
- Gráfico de aprendizado do PPO, com o saldo de cada sessão durante o treino.

---

## Estrutura do projeto

```
ambiente.py        regras do jogo e a rede DQN
agente.py          treino e avaliação do DQN
ppo.py             treino e avaliação do PPO
comparar.py        gráficos dos três agentes
credits.txt        autor da pixelart base do cavalinho
app.py             demonstração com o DQN
app_ppo.py         demonstração com o PPO
pista.py           desenho da pista e dos cavalos
telas.py           painel de resultados
assets.py          carregamento de imagens, sons e fontes
config.py          parâmetros do projeto
resultados/        checkpoints, saldos e gráficos
slides/            slides para apresentacao nas aulas
sim/               pasta com duas simulacoes gravadas
graficos/          graficos dos resultados obtidos durante os treinos
e demais arquivos...

```

---

**Autor:** Rafael Morais
