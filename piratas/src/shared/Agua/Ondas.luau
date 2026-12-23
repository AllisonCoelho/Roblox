--!strict
-- Ondas do Mar do Fundo: matemática pura da água (servidor, cliente e testes usam a mesma).
--
-- Engenharia reversa dos mares dos jogos de pirata do Roblox (ver piratas/docs/AGUA.md):
--   * superfície em malha que segue a câmera, deslocada por ondas de Gerstner (cristas pontudas);
--   * cor por profundidade (turquesa no raso, azul fundo no alto-mar) e espuma nas cristas e na costa;
--   * o mesmo relógio do servidor em todos os clientes, para barcos e jogadores boiarem igual.
-- O que é nosso:
--   * facetado low-poly (o estilo do kit Nexo), sem textura rolando;
--   * a Cascata empurra anéis de ondulação que descem pelo Fundo e uma corrente que leva as coisas
--     para longe dela;
--   * "água nova" da Nascente: perto da Cascata o mar é mais claro e esverdeado, e escurece longe.

local Ondas = {}

Ondas.NIVEL = 0 -- Y da superfície parada (studs)

export type Onda =
	{ dx: number, dz: number, comprimento: number, amplitude: number, periodo: number }

-- Ondas de vento (Gerstner). Período em segundos: o mar é estilizado, mais lento que o real.
Ondas.VENTO = {
	{ dx = 0.94, dz = 0.34, comprimento = 210, amplitude = 2.4, periodo = 10.5 },
	{ dx = -0.37, dz = 0.93, comprimento = 110, amplitude = 1.3, periodo = 7.0 },
	{ dx = 0.80, dz = -0.60, comprimento = 52, amplitude = 0.6, periodo = 4.6 },
	{ dx = -0.98, dz = -0.20, comprimento = 29, amplitude = 0.3, periodo = 3.2 },
} :: { Onda }

Ondas.INCLINACAO = 0.55 -- 0 = senoide lisa, 1 = cristas no limite (laço)

-- Ondulação da Cascata (anéis que saem do pé da queda d'água)
Ondas.CASCATA = {
	x = 0,
	z = -870,
	comprimento = 64,
	amplitude = 3.2,
	periodo = 3.6,
	alcance = 520, -- studs até sumir
	espuma = 160, -- raio de espuma branca na bacia
	corrente = 14, -- studs/s junto da queda
}

Ondas.PALETA = {
	raso = { 0.36, 0.86, 0.80 },
	medio = { 0.12, 0.56, 0.76 },
	fundo = { 0.06, 0.24, 0.50 },
	nova = { 0.45, 0.92, 0.78 }, -- água nova da Nascente
	espuma = { 0.94, 0.98, 1.0 },
}

local TAU = math.pi * 2

local function limitar(v: number, a: number, b: number): number
	if v < a then
		return a
	elseif v > b then
		return b
	end
	return v
end

local function misturar(a: { number }, b: { number }, k: number): (number, number, number)
	return a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k, a[3] + (b[3] - a[3]) * k
end

local AMPLITUDE_TOTAL = 0
for _, o in Ondas.VENTO do
	AMPLITUDE_TOTAL += o.amplitude
end
Ondas.AMPLITUDE_TOTAL = AMPLITUDE_TOTAL + Ondas.CASCATA.amplitude

-- Quanto a onda encolhe no raso: 1 no alto-mar, 0.2 junto da areia.
function Ondas.fatorRaso(prof: number?): number
	if prof == nil then
		return 1
	end
	return 0.2 + 0.8 * limitar(prof / 24, 0, 1)
end

-- Deslocamento de Gerstner do ponto (x, z) parado no tempo t. Retorna dx, dy, dz.
function Ondas.deslocamento(
	x: number,
	z: number,
	t: number,
	prof: number?
): (number, number, number)
	local raso = Ondas.fatorRaso(prof)
	local ox, oy, oz = 0, 0, 0
	local n = #Ondas.VENTO
	for _, o in Ondas.VENTO do
		local k = TAU / o.comprimento
		local w = TAU / o.periodo
		local a = o.amplitude * raso
		local f = k * (o.dx * x + o.dz * z) - w * t
		local q = Ondas.INCLINACAO / (k * o.amplitude * n)
		local c = math.cos(f)
		ox += q * a * o.dx * c
		oz += q * a * o.dz * c
		oy += a * math.sin(f)
	end
	-- anéis da Cascata
	local cc = Ondas.CASCATA
	local rx, rz = x - cc.x, z - cc.z
	local d = math.sqrt(rx * rx + rz * rz)
	if d < cc.alcance and d > 1 then
		local queda = (1 - d / cc.alcance)
		local a = cc.amplitude * queda * queda * raso
		local k = TAU / cc.comprimento
		local f = k * d - (TAU / cc.periodo) * t
		local q = Ondas.INCLINACAO / (k * cc.amplitude * 2)
		local c = math.cos(f)
		ox += q * a * (rx / d) * c
		oz += q * a * (rz / d) * c
		oy += a * math.sin(f)
	end
	return ox, oy, oz
end

-- Altura da água em (x, z): inverte o deslocamento horizontal com duas iterações (bom o bastante
-- para boiar barcos e jogadores).
function Ondas.altura(x: number, z: number, t: number, prof: number?): number
	local px, pz = x, z
	for _ = 1, 2 do
		local dx, _, dz = Ondas.deslocamento(px, pz, t, prof)
		px, pz = x - dx, z - dz
	end
	local _, dy, _ = Ondas.deslocamento(px, pz, t, prof)
	return Ondas.NIVEL + dy
end

-- Espuma de 0 a 1: cristas altas, faixas que batem na costa e a bacia da Cascata.
function Ondas.espuma(x: number, z: number, t: number, dy: number, prof: number?): number
	local crista = limitar((dy / (AMPLITUDE_TOTAL * 0.55) - 0.62) * 3, 0, 1)
	local costa = 0
	if prof ~= nil and prof < 14 then
		local faixa = math.sin(prof * 0.55 + t * 1.7) * 0.5 + 0.5 -- linhas que andam para a areia
		costa = limitar((1 - prof / 14) * 1.4, 0, 1) * (faixa > 0.55 and 1 or 0.25)
		if prof < 2.5 then
			costa = 1
		end
	end
	local cc = Ondas.CASCATA
	local d = math.sqrt((x - cc.x) ^ 2 + (z - cc.z) ^ 2)
	local bacia = 0
	if d < cc.espuma * 1.6 then
		local borda = math.sin(d * 0.12 - t * 2.4) * 0.5 + 0.5
		bacia = limitar(1 - d / cc.espuma, 0, 1)
			+ (d < cc.espuma * 1.6 and borda > 0.8 and 0.5 or 0)
	end
	return limitar(math.max(crista, costa, bacia), 0, 1)
end

-- Cor da água (r, g, b de 0 a 1) para profundidade, espuma e distância da Cascata.
function Ondas.cor(prof: number?, espuma: number, x: number, z: number): (number, number, number)
	local p = Ondas.PALETA
	local r, g, b
	local pr = prof or 80
	if pr < 10 then
		r, g, b = misturar(p.raso, p.medio, pr / 10)
	else
		r, g, b = misturar(p.medio, p.fundo, limitar((pr - 10) / 50, 0, 1))
	end
	local cc = Ondas.CASCATA
	local d = math.sqrt((x - cc.x) ^ 2 + (z - cc.z) ^ 2)
	local nova = limitar(1 - d / 700, 0, 1) * 0.6
	r, g, b = r + (p.nova[1] - r) * nova, g + (p.nova[2] - g) * nova, b + (p.nova[3] - b) * nova
	return r + (p.espuma[1] - r) * espuma,
		g + (p.espuma[2] - g) * espuma,
		b + (p.espuma[3] - b) * espuma
end

-- Corrente na superfície (studs/s): sai da Cascata e enfraquece com a distância.
function Ondas.corrente(x: number, z: number): (number, number)
	local cc = Ondas.CASCATA
	local rx, rz = x - cc.x, z - cc.z
	local d = math.sqrt(rx * rx + rz * rz)
	if d < 1 or d > cc.alcance * 1.5 then
		return 0, 0
	end
	local forca = cc.corrente * (1 - d / (cc.alcance * 1.5))
	return rx / d * forca, rz / d * forca
end

-- Profundidade em (x, z) a partir de uma grade (ProfundidadeSucata). nil = fora da grade (alto-mar).
-- Retorna 0 em terra.
function Ondas.profundidade(grade: any, x: number, z: number): number?
	local fx = (x - grade.x0) / grade.passo
	local fz = (z - grade.z0) / grade.passo
	if fx < 0 or fz < 0 or fx >= grade.colunas - 1 or fz >= grade.linhas - 1 then
		return nil
	end
	local c, r = math.floor(fx), math.floor(fz)
	local ux, uz = fx - c, fz - r
	local function valor(cc: number, rr: number): number
		local i = (rr * grade.colunas + cc) * 2 + 1
		local v = tonumber(string.sub(grade.dados, i, i + 1), 16) :: number
		return if v == 255 then 0 else v / 2
	end
	local a = valor(c, r) + (valor(c + 1, r) - valor(c, r)) * ux
	local b = valor(c, r + 1) + (valor(c + 1, r + 1) - valor(c, r + 1)) * ux
	return a + (b - a) * uz
end

return Ondas
