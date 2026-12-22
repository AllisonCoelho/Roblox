-- Testes das regras da gravura. Rodar da raiz do repositório: luau piratas/testes/gravura.luau
local R = require("../src/shared/Gravura/Revelacao")

local falhas, total = 0, 0
local function ok(cond, nome)
	total += 1
	if not cond then
		falhas += 1
		print("FALHOU: " .. nome)
	end
end

ok(R.papel("Arvore_Pintado") == "Pintado", "papel pintado")
ok(R.papel("CasaDeCasco_Esboco") == "Esboco", "papel esboço")
ok(R.papel("Rocha_Contorno") == "Contorno", "papel contorno")
ok(R.papel("Rocha") == nil, "sem papel")
ok(R.papel("Rocha_Outro") == nil, "papel desconhecido")

ok(R.deveRevelar(10, false), "perto revela")
ok(not R.deveRevelar(10, true), "já revelada não repete")
ok(not R.deveRevelar(R.RAIO + 1, false), "longe não revela")
ok(R.deveRevelar(R.RAIO, false), "no limite revela")

ok(R.atraso(0) == 0, "atraso zero perto")
ok(math.abs(R.atraso(R.RAIO) - R.ATRASO_MAX) < 1e-9, "atraso máximo na borda")
ok(R.atraso(R.RAIO * 3) == R.ATRASO_MAX, "atraso limitado")

ok(R.progresso(0) == 0 and R.progresso(R.DURACAO) == 1, "progresso nas pontas")
ok(R.progresso(-1) == 0 and R.progresso(99) == 1, "progresso limitado")
local antes = -1
for i = 0, 100 do
	local p = R.progresso(i / 100 * R.DURACAO)
	ok(p >= antes, "progresso sobe " .. i)
	antes = p
	local te, tp, tc = R.transparencias(p)
	-- nunca as duas versões transparentes ao mesmo tempo (buraco na peça)
	ok(te == 0 or tp == 0, "sem buraco " .. i)
	ok(tp >= 0 and tp <= 1 and tc >= 0 and tc <= 1, "faixa " .. i)
end
local te, tp, tc = R.transparencias(0)
ok(te == 0 and tp == 1 and tc == 1, "começo: só lápis")
te, tp, tc = R.transparencias(1)
ok(te == 1 and tp == 0 and tc == 0, "fim: só tinta e contorno")

print(string.format("gravura: %d testes, %d falhas", total, falhas))
if falhas > 0 then
	error("testes falharam")
end
