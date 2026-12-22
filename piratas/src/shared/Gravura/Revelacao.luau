--!strict
-- Regras da gravura (Carta Náutica): cada peça nasce a lápis e é pintada quando o jogador chega perto.
-- Sem nada de Roblox aqui, para dar para testar fora do Studio.

local Revelacao = {}

Revelacao.RAIO = 70 -- studs: perto assim, o cartógrafo "pinta" a peça
Revelacao.DURACAO = 1.2 -- segundos do lápis virando tinta
Revelacao.ATRASO_MAX = 0.6 -- espalha o começo pela distância (a tinta escorre de perto para longe)

-- Partes de uma peça: <Nome>_Pintado, <Nome>_Esboco, <Nome>_Contorno
function Revelacao.papel(nomeDaParte: string): string?
	local fim = string.match(nomeDaParte, "_(%a+)$")
	if fim == "Pintado" or fim == "Esboco" or fim == "Contorno" then
		return fim
	end
	return nil
end

-- Uma vez pintada, a peça não volta a ser lápis (é o mapa sendo desenhado).
function Revelacao.deveRevelar(distancia: number, jaRevelada: boolean): boolean
	return not jaRevelada and distancia <= Revelacao.RAIO
end

-- Atraso pela distância: peças mais perto pintam primeiro.
function Revelacao.atraso(distancia: number): number
	local f = math.clamp(distancia / Revelacao.RAIO, 0, 1)
	return f * Revelacao.ATRASO_MAX
end

-- Progresso 0..1 da tinta no tempo t (desde o início), com suavização.
function Revelacao.progresso(t: number): number
	local x = math.clamp(t / Revelacao.DURACAO, 0, 1)
	return x * x * (3 - 2 * x)
end

-- Transparências {esboço, pintado, contorno} para um progresso p.
-- O pintado entra primeiro; o esboço só some no fim, para nunca abrir um buraco na peça.
function Revelacao.transparencias(p: number): (number, number, number)
	local pintado = 1 - math.clamp(p * 1.6, 0, 1)
	local esboco = if p >= 1 then 1 else 0
	local contorno = 1 - math.clamp((p - 0.3) / 0.7, 0, 1)
	return esboco, pintado, contorno
end

return Revelacao
