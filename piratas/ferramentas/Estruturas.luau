--!strict
-- GERADO por assets/blender/dados_teste.py. Não editar à mão.
-- Medidas em studs, no eixo do Roblox, com a origem da estrutura em (0, 0, 0) e o chão em y = 0.

export type Dados = {
	chave: string,
	prefixo: string, -- começo do nome das MeshParts no FBX
	tamanho: { number },
	centro: { number }, -- centro da caixa em relação à origem
	malhas: number,
	agua: number?, -- altura da água, quando tem
	jogador: { number }, -- lugar do boneco da ficha
	luzes: { { number } },
}

local lista: { Dados } = {
	{
		chave = "virado",
		prefixo = "CascoVirado_",
		tamanho = { 65.45, 17.4, 25.47 },
		centro = { -6.69, 7.91, 2.14 },
		malhas = 9,
		agua = nil,
		jogador = { -16, 0, 6 },
		luzes = {
			{ -21.7, 4.7, -3.9 },
			{ -6, 7.3, -0 },
			{ 6, 7.3, -0 },
			{ -26, 6.2, 2.6 },
		},
	},
	{
		chave = "popa",
		prefixo = "CasadaPopa_",
		tamanho = { 55.82, 33.75, 23.24 },
		centro = { 10.09, 15.68, -0.22 },
		malhas = 12,
		agua = nil,
		jogador = { 2, 0, 6 },
		luzes = {
			{ -1.4, 4.7, 3.6 },
			{ 33.5, 27.7, -0 },
			{ 18, 7.7, -0.5 },
			{ 27, 7.7, -0.5 },
			{ 26, 18.3, -0 },
			{ -7, 6.2, -5.4 },
		},
	},
	{
		chave = "barraco",
		prefixo = "BarracodeRemendos_",
		tamanho = { 32.44, 16.36, 13.48 },
		centro = { -7.9, 7.95, -0.13 },
		malhas = 7,
		agua = nil,
		jogador = { -12, 0, 6 },
		luzes = {
			{ -8.2, 6.5, 2.8 },
		},
	},
	{
		chave = "farol",
		prefixo = "farol_",
		tamanho = { 36.21, 63.64, 32.11 },
		centro = { -6.06, 30.64, -4.31 },
		malhas = 12,
		agua = nil,
		jogador = { -14, 0, 12 },
		luzes = {
			{ 0, 49.7, -0 },
			{ 0, 41.8, 3 },
			{ -5.5, 4.3, 3.2 },
			{ 3, 1.5, -15.5 },
		},
	},
	{
		chave = "espinhaco",
		prefixo = "espinhaco_",
		tamanho = { 180.05, 74.94, 126.45 },
		centro = { 4.68, 33.28, 15.08 },
		malhas = 19,
		agua = nil,
		jogador = { -14, 0, 24 },
		luzes = {
			{ 9.6, 5.1, 52.4 },
		},
	},
	{
		chave = "lagoa",
		prefixo = "lagoa_",
		tamanho = { 160.02, 28.37, 132.02 },
		centro = { -0, 4.12, -0 },
		malhas = 15,
		agua = 0,
		jogador = { -52, 2, -4 },
		luzes = {
			{ 24, 7.3, 8 },
			{ -36, 7.9, -5.8 },
			{ -2, 7.9, 4.2 },
			{ 20, 7.9, 4.2 },
		},
	},
	{
		chave = "costelas",
		prefixo = "costelas_",
		tamanho = { 290, 118.74, 216 },
		centro = { 0, 47.88, -0 },
		malhas = 38,
		agua = -2,
		jogador = { 14, -0.07, 17 },
		luzes = {
			{ 8, 3.01, 11.7 },
			{ -5.16, 4.6, -2.69 },
			{ 0.9, 4.7, -0.2 },
			{ -48.45, 16.97, 6.35 },
			{ 43.99, 70.96, -21.71 },
		},
	},
	{
		chave = "naufragio",
		prefixo = "naufragio_",
		tamanho = { 230, 68.59, 184 },
		centro = { 0, 19.25, -0 },
		malhas = 43,
		agua = 0,
		jogador = { 25.63, 19.85, -9.88 },
		luzes = {
			{ 27.62, 14.84, -6.36 },
			{ -59.17, 27.54, 1.29 },
			{ -47.98, 17.7, -3.96 },
			{ -47.06, 16.77, -2.26 },
			{ -41.12, 1.84, 19.95 },
		},
	},
	{
		chave = "acampamento",
		prefixo = "acampamento_",
		tamanho = { 240, 56.36, 200 },
		centro = { -2, 17.18, -0 },
		malhas = 40,
		agua = -1.6,
		jogador = { -12, -0.16, 10 },
		luzes = {
			{ -7.6, 6.8, -2 },
			{ 7.7, 5.1, -1.95 },
			{ -69.6, 6, 1.4 },
			{ 1.4, 7.8, -6 },
			{ 27.54, 6.98, -27.25 },
			{ -8.72, 7.4, -35.47 },
			{ 10.5, 29.54, 19 },
			{ -29.44, 2.58, -25.54 },
			{ -24, 2.7, 37.2 },
			{ -70.46, 0.04, -10.89 },
			{ 12, 2.74, 3.7 },
		},
	},
	{
		chave = "bateria",
		prefixo = "bateria_",
		tamanho = { 194, 59.17, 168 },
		centro = { -13, 16.41, -0 },
		malhas = 55,
		agua = 0,
		jogador = { 6, 13.1, -0 },
		luzes = {
			{ -17.48, 19.7, 9.78 },
			{ -9.6, 16.2, 6.25 },
			{ -6.89, 18.9, -13.43 },
			{ -26.66, 21.6, -15.86 },
			{ -28.74, 21.6, -8.14 },
		},
	},
}

return lista
