
extends Control

var agente_selecionado: OptionButton
var quantidade_sessoes: SpinBox
var continuar_anterior: CheckBox
var status_label: Label
var progresso_label: Label
var barra_progresso: ProgressBar

const WSL_PROJECT_PATH = "/mnt/c/Users/admin/Documents/GBC063---IA-UFU"

var processo_id: int = -1
var caminho_status: String = ""
var tempo_atualizacao: float = 0.0
var executando := false

func _ready():
	criar_interface()


func criar_interface():
	var fundo = ColorRect.new()
	fundo.color = Color("#192b25")
	fundo.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(fundo)

	var centralizador = CenterContainer.new()
	centralizador.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(centralizador)

	var painel = PanelContainer.new()
	painel.custom_minimum_size = Vector2(620, 510)
	centralizador.add_child(painel)

	var estilo = StyleBoxFlat.new()
	estilo.bg_color = Color("#263d32")
	estilo.set_corner_radius_all(12)
	estilo.set_content_margin_all(25)
	painel.add_theme_stylebox_override("panel", estilo)

	var coluna = VBoxContainer.new()
	coluna.add_theme_constant_override("separation", 15)
	painel.add_child(coluna)

	var titulo = Label.new()
	titulo.text = "CENTRO DE TREINAMENTO"
	titulo.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	titulo.add_theme_font_size_override("font_size", 27)
	titulo.add_theme_color_override("font_color", Color("#e6b957"))
	coluna.add_child(titulo)

	var descricao = Label.new()
	descricao.text = "Configure seu experimento"
	descricao.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	coluna.add_child(descricao)

	adicionar_separador(coluna)

	# Escolha do agente
	adicionar_rotulo(coluna, "AGENTE DE INTELIGÊNCIA ARTIFICIAL")

	agente_selecionado = OptionButton.new()
	agente_selecionado.add_item("DQN")
	agente_selecionado.add_item("PPO")
	coluna.add_child(agente_selecionado)

	# Quantidade de sessões
	adicionar_rotulo(coluna, "QUANTIDADE DE SESSÕES")

	quantidade_sessoes = SpinBox.new()
	quantidade_sessoes.min_value = 100
	quantidade_sessoes.max_value = 100000
	quantidade_sessoes.step = 100
	quantidade_sessoes.value = 1000
	coluna.add_child(quantidade_sessoes)

	# Retomada
	continuar_anterior = CheckBox.new()
	continuar_anterior.text = "Continuar treinamento anterior"
	coluna.add_child(continuar_anterior)

	adicionar_separador(coluna)

	# Botão iniciar
	var iniciar = Button.new()
	iniciar.text = "INICIAR TREINAMENTO"
	iniciar.custom_minimum_size = Vector2(0, 48)
	iniciar.pressed.connect(_on_iniciar_pressed)
	coluna.add_child(iniciar)

	# Status
	status_label = Label.new()
	status_label.text = "STATUS: AGUARDANDO"
	status_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	status_label.add_theme_color_override("font_color", Color("#e6b957"))
	coluna.add_child(status_label)

	progresso_label = Label.new()
	progresso_label.text = "Sessões concluídas: 0 / 1000"
	progresso_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	coluna.add_child(progresso_label)

	barra_progresso = ProgressBar.new()
	barra_progresso.min_value = 0
	barra_progresso.max_value = 100
	barra_progresso.value = 0
	barra_progresso.show_percentage = true
	coluna.add_child(barra_progresso)

	adicionar_separador(coluna)

	var voltar = Button.new()
	voltar.text = "VOLTAR AO MENU"
	voltar.pressed.connect(_on_voltar_pressed)
	coluna.add_child(voltar)


func adicionar_rotulo(coluna: VBoxContainer, texto: String):
	var rotulo = Label.new()
	rotulo.text = texto
	rotulo.add_theme_color_override("font_color", Color("#e6b957"))
	coluna.add_child(rotulo)


func adicionar_separador(coluna: VBoxContainer):
	var separador = HSeparator.new()
	coluna.add_child(separador)




func _on_iniciar_pressed():
	if executando:
		return

	var agente = agente_selecionado.get_item_text(
		agente_selecionado.selected
	)

	if agente != "DQN":
		status_label.text = "PPO ainda não integrado."
		return

	var sessoes = int(quantidade_sessoes.value)

	if not continuar_anterior.button_pressed:
		status_label.text = "Marque continuar treinamento."
		return

	var run_id = "godot_" + str(Time.get_unix_time_from_system())

	# Caminho do status visto pelo Windows.
	caminho_status = (
	    "C:/Users/admin/Documents/GBC063---IA-UFU/"
		+ "resultados/interface/execucoes/"
		+ run_id + "/status.json"
	)
	print("CAMINHO DO STATUS: ", caminho_status)

	# Comando que será executado dentro do WSL.
	var comando = (
		"cd '%s' && ./.venv/bin/python worker_treinamento.py "
		+ "--sessoes %d --run-id %s"
	) % [WSL_PROJECT_PATH, sessoes, run_id]

	var argumentos = [
		"bash",
		"-lc",
		comando
	]

	processo_id = OS.create_process("wsl.exe", argumentos)

	if processo_id == -1:
		status_label.text = "Não foi possível iniciar o WSL."
		return

	executando = true
	tempo_atualizacao = 0.0

	barra_progresso.value = 0
	progresso_label.text = "Preparando treinamento..."
	status_label.text = "INICIANDO DQN..."



func _on_voltar_pressed():
	get_tree().change_scene_to_file("res://scenes/menu.tscn")
	


func _process(delta):
	if not executando:
		return

	tempo_atualizacao += delta

	if tempo_atualizacao < 0.5:
		return

	tempo_atualizacao = 0.0
	
	print("PROCURANDO STATUS: ", caminho_status)
	var arquivo = FileAccess.open(caminho_status, FileAccess.READ)

	if arquivo == null:
		print("FALHA AO ABRIR STATUS!")
		print("Erro: ", FileAccess.get_open_error())
		return

	var conteudo = arquivo.get_as_text()
	arquivo.close()

	print("CONTEÚDO LIDO PELO GODOT: ", conteudo)

	var dados = JSON.parse_string(conteudo)

	if typeof(dados) != TYPE_DICTIONARY:
		print("ERRO AO INTERPRETAR JSON!")
		return
	if typeof(dados) != TYPE_DICTIONARY:
		return

	var estado = dados.get("estado", "")

	if estado == "iniciando":
		status_label.text = "PREPARANDO AMBIENTE..."
		return

	if estado == "treinando":
		var concluidas = int(dados.get("concluidas", 0))
		var total = int(dados.get("total", 1))

		barra_progresso.value = (
			float(concluidas) / max(total, 1)
		) * 100.0

		progresso_label.text = (
			"Sessões: %d / %d | Acumuladas: %d"
			% [
				concluidas,
				total,
				dados.get("sessoes_acumuladas", 0)
			]
		)

		status_label.text = (
			"TREINANDO | Saldo: %.2f | Média: %.2f | Epsilon: %.3f"
			% [
				dados.get("saldo", 0.0),
				dados.get("media", 0.0),
				dados.get("epsilon", 0.0)
			]
		)

	elif estado == "concluido":
		executando = false
		barra_progresso.value = 100

		status_label.text = "TREINAMENTO CONCLUÍDO!"

		progresso_label.text = (
			"Total acumulado: %d sessões"
			% dados.get("sessoes_acumuladas", 0)
		)

	elif estado == "erro":
		executando = false
		status_label.text = "ERRO NO TREINAMENTO"

		print("Erro Python: ", dados.get("detalhes", ""))
		print("Mensagem: ", dados.get("mensagem", "Erro desconhecido"))
