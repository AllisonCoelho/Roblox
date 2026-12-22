-- Testes da água: rodar com `luau piratas/testes/agua.luau` a partir da raiz do repositório.
local Ondas = require("../src/shared/Agua/Ondas")
local Grade = require("../src/shared/Agua/ProfundidadeSucata")

local falhas, total = 0, 0
local function checar(nome: string, ok: boolean)
	total += 1
	if not ok then
		falhas += 1
		print("FALHOU: " .. nome)
	end
end

-- mesma entrada, mesmo resultado (servidor e clientes concordam)
local a = Ondas.altura(123, -456, 78.9)
checar("determinístico", a == Ondas.altura(123, -456, 78.9))

-- a altura fica dentro da soma das amplitudes
local maior = 0
for i = 1, 400 do
	local h = Ondas.altura(i * 37 % 2000 - 1000, i * 91 % 2000 - 1000, i * 0.37)
	maior = math.max(maior, math.abs(h - Ondas.NIVEL))
end
checar("altura limitada", maior <= Ondas.AMPLITUDE_TOTAL + 0.01)
checar("o mar mexe", maior > 1)

-- altura() inverte o deslocamento: o vértice deslocado cai onde altura() diz
for _, p in { { 300, 200 }, { -800, 900 }, { 40, -700 } } do
	local t = 12.3
	local dx, dy, dz = Ondas.deslocamento(p[1], p[2], t)
	local h = Ondas.altura(p[1] + dx, p[2] + dz, t)
	checar("inversão em " .. p[1] .. "," .. p[2], math.abs(h - (Ondas.NIVEL + dy)) < 0.35)
end

-- onda menor no raso
local _, fundo = Ondas.deslocamento(500, 500, 3, 80)
local _, raso = Ondas.deslocamento(500, 500, 3, 1)
checar("raso encolhe a onda", math.abs(raso) < math.abs(fundo) + 1e-6)

-- espuma e cor no intervalo
for i = 1, 200 do
	local x, z, t = i * 13 - 1300, i * 7 - 700, i * 0.2
	local e = Ondas.espuma(x, z, t, (i % 9) - 4, (i % 30))
	checar("espuma 0..1", e >= 0 and e <= 1)
	local r, g, b = Ondas.cor(i % 70, e, x, z)
	checar("cor 0..1", r >= 0 and r <= 1 and g >= 0 and g <= 1 and b >= 0 and b <= 1)
end
checar("espuma na beira da areia", Ondas.espuma(1200, 1200, 0, 0, 1) == 1)
checar(
	"espuma na bacia da Cascata",
	Ondas.espuma(Ondas.CASCATA.x, Ondas.CASCATA.z + 20, 0, 0, 30) > 0.8
)

-- corrente sai da Cascata
local vx, vz = Ondas.corrente(0, -600)
checar("corrente para longe da Cascata", vz > 0 and math.abs(vx) < 1e-6)
local fx, fz = Ondas.corrente(5000, 5000)
checar("sem corrente longe", fx == 0 and fz == 0)

-- grade de profundidade da Sucata
checar("alto-mar fora da grade", Ondas.profundidade(Grade, 9000, 9000) == nil)
checar("centro da ilha é terra", Ondas.profundidade(Grade, 0, 0) == 0)
local borda = Ondas.profundidade(Grade, -1380, 1000)
checar("borda da grade é mar fundo", borda ~= nil and borda > 10)
checar("tamanho dos dados", #Grade.dados == Grade.colunas * Grade.linhas * 2)

print(string.format("água: %d testes, %d falhas", total, falhas))
if falhas > 0 then
	error("testes da água falharam")
end
