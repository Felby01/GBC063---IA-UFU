
extends Control

const FUNDO = Color("#142b24")
const VERDE = Color("#254b35")
const DOURADO = Color("#e6b957")
const CREME = Color("#f4e8c8")

var mensagem_status: Label


func _ready():
	desenhar_fundo()
	criar_interface()


func _draw():
	# Céu
	draw_rect(Rect2(0, 0, 1100, 600), FUNDO)

	# Sol
	draw_circle(Vector2(850, 125), 65, Color("#d9a84e"))

	# Montanhas ao fundo
	draw_colored_polygon(
		PackedVector2Array([
			Vector2(0, 270),
			Vector2(200, 150),
			Vector2(400, 270),
			Vector2(650, 165),
			Vector2(900, 270),
			Vector2(1100, 180),
			Vector2(1100, 600),
			Vector2(0, 600)
		]),
		VERDE
	)

	# Pista
	draw_rect(Rect2(0, 405, 1100, 195), Color("#75513b"))
	draw_rect(Rect2(0, 415, 1100, 8), DOURADO)
	draw_rect(Rect2(0, 565, 1100, 8), DOURADO)

	# Linhas decorativas da pista
	for i in range(0, 1100, 80):
		draw_rect(
			Rect2(i, 470, 40, 4),
			Color("#b78b58")
		)


func desenhar_fundo():
	queue_redraw()


func criar_interface():
	# Pequena identificação
	var identificacao = Label.new()
	identificacao.text = "EST. 2026  |  AI RACING PROJECT"
	identificacao.position = Vector2(35, 25)
	identificacao.add_theme_color_override("font_color", DOURADO)
	identificacao.add_theme_font_size_override("font_size", 15)
	add_child(identificacao)

	# Título
	var titulo = Label.new()
	titulo.text = "HIPÓDROMO IA"
	titulo.position = Vector2(200, 65)
	titulo.size = Vector2(700, 80)
	titulo.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	titulo.add_theme_color_override("font_color", CREME)
	titulo.add_theme_font_size_override("font_size", 58)
	titulo.add_theme_color_override("font_shadow_color", Color.BLACK)
	titulo.add_theme_constant_override("shadow_offset_x", 3)
	titulo.add_theme_constant_override("shadow_offset_y", 3)
	add_child(titulo)

	# Subtítulo
	var subtitulo = Label.new()
	subtitulo.text = "UMA CORRIDA ENTRE INTELIGÊNCIA E VELOCIDADE"
	subtitulo.position = Vector2(200, 145)
	subtitulo.size = Vector2(700, 35)
	subtitulo.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	subtitulo.add_theme_color_override("font_color", DOURADO)
	subtitulo.add_theme_font_size_override("font_size", 16)
	add_child(subtitulo)

	# Botões
	var opcoes = [
		"Assistir corrida",
		"Centro de treinamento",
		"Comparar agentes",
        "Sair"
	]

	for i in range(opcoes.size()):
		criar_botao(opcoes[i], 260 + i * 62)


func criar_botao(texto: String, pos_y: float):
	var botao = Button.new()

	botao.text = texto
	botao.position = Vector2(380, pos_y)
	botao.size = Vector2(340, 48)

	botao.add_theme_font_size_override("font_size", 19)
	botao.add_theme_color_override("font_color", CREME)
	botao.add_theme_color_override("font_hover_color", Color.WHITE)
	botao.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND

	var normal = StyleBoxFlat.new()
	normal.bg_color = Color("#294d38")
	normal.border_color = DOURADO
	normal.set_border_width_all(2)
	normal.set_corner_radius_all(5)

	var hover = StyleBoxFlat.new()
	hover.bg_color = Color("#527b4e")
	hover.border_color = Color.WHITE
	hover.set_border_width_all(2)
	hover.set_corner_radius_all(5)

	var pressionado = StyleBoxFlat.new()
	pressionado.bg_color = Color("#182f24")
	pressionado.border_color = DOURADO
	pressionado.set_border_width_all(2)
	pressionado.set_corner_radius_all(5)

	botao.add_theme_stylebox_override("normal", normal)
	botao.add_theme_stylebox_override("hover", hover)
	botao.add_theme_stylebox_override("pressed", pressionado)
	botao.add_theme_stylebox_override("focus", StyleBoxEmpty.new())

	botao.pressed.connect(_on_opcao_selecionada.bind(texto))

	add_child(botao)



func _on_opcao_selecionada(opcao: String):
	var caminho = ""

	match opcao:
		"Assistir corrida":
			caminho = "res://scenes/corrida.tscn"

		"Centro de treinamento":
			caminho = "res://scenes/treinamento.tscn"

		"Comparar agentes":
			caminho = "res://scenes/comparacao.tscn"

		"Sair":
			get_tree().quit()
			return

	if caminho != "":
		get_tree().change_scene_to_file(caminho)
