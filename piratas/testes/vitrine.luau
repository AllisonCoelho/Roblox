-- Testes da vitrine de teste. Rodar da raiz do repositório: luau piratas/testes/vitrine.luau
local L = require("../src/shared/Vitrine/Lista")
local E = require("../ferramentas/Estruturas")

local falhas, total = 0, 0
local function ok(cond, nome)
	total += 1
	if not cond then
		falhas += 1
		print("FALHOU: " .. nome)
	end
end

local vista = {}
for i, item in L.ordem do
	ok(L.valida(item.chave), "válida: " .. item.chave)
	ok(item.nome ~= "" and utf8.len(item.nome) <= 22, "nome cabe no botão: " .. item.nome)
	ok(not vista[item.chave], "sem repetir: " .. item.chave)
	vista[item.chave] = true
	ok(E[i] ~= nil and E[i].chave == item.chave, "mesma ordem do preparador: " .. item.chave)
end
ok(#E == #L.ordem, "nenhuma estrutura de fora da lista")

for _, ruim in { "", "REI", "rei ", "../rei", 1, true, {}, 0 / 0 } :: { any } do
	ok(not L.valida(ruim), "recusa " .. tostring(ruim))
end
ok(not L.valida(nil), "recusa nil")

ok(L.liberado(10, nil), "primeiro pedido passa")
ok(not L.liberado(10.5, 10), "pedido em seguida é recusado")
ok(L.liberado(11, 10), "depois da espera passa")

print(string.format("vitrine: %d testes, %d falhas", total, falhas))
if falhas > 0 then
	error("testes falharam")
end
