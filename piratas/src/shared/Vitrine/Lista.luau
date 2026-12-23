--!strict
-- Estruturas da vitrine de teste, na ordem da fila. A chave é a mesma do FBX e de ferramentas/Estruturas.luau.

export type Item = { chave: string, nome: string }

local ordem: { Item } = {
	{ chave = "virado", nome = "Casco Virado" },
	{ chave = "popa", nome = "Casa da Popa" },
	{ chave = "barraco", nome = "Barraco de Remendos" },
	{ chave = "farol", nome = "Farol da Vela Acesa" },
	{ chave = "espinhaco", nome = "Cume do Espinhaço" },
	{ chave = "lagoa", nome = "Lagoa dos Afogados" },
	{ chave = "costelas", nome = "Costelas do Gigante" },
	{ chave = "naufragio", nome = "Rainha das Marés" },
	{ chave = "acampamento", nome = "Família Anzol" },
	{ chave = "bateria", nome = "Bateria do Leste" },
	{ chave = "rei", nome = "Rei sem Cabeça" },
	{ chave = "palacio", nome = "Palácio Caído" },
	{ chave = "aqueduto", nome = "Aqueduto da Nascente" },
	{ chave = "capela", nome = "Capela dos Caídos" },
	{ chave = "arvore", nome = "Árvore Torta" },
}

local Lista = { ordem = ordem, ESPERA = 1 }

-- O pedido vem do cliente: só vale texto que seja uma das chaves da lista.
function Lista.valida(chave: unknown): boolean
	if type(chave) ~= "string" then
		return false
	end
	for _, item in ordem do
		if item.chave == chave then
			return true
		end
	end
	return false
end

-- Um pedido por segundo por jogador (nil = primeiro pedido).
function Lista.liberado(agora: number, ultimo: number?): boolean
	return ultimo == nil or agora - ultimo >= Lista.ESPERA
end

return Lista
