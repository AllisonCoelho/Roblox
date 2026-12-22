--!strict
-- Teste da gravura: peças com a tag "Gravura" começam a lápis e viram tinta quando o jogador chega perto.
--
-- Cada peça é um Model (ou Folder) com 3 MeshParts importadas do FBX:
--   <Nome>_Esboco   textura a lápis (aparece de começo)
--   <Nome>_Pintado  textura aquarela + nanquim
--   <Nome>_Contorno casca invertida escura (sem textura)
-- Atributo opcional "JaRevelada" = true na peça para começar pintada.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Revelacao = require(
	ReplicatedStorage:WaitForChild("Piratas"):WaitForChild("Gravura"):WaitForChild("Revelacao")
)

type Peca = {
	raiz: Instance,
	esboco: { BasePart },
	pintado: { BasePart },
	contorno: { BasePart },
	revelada: boolean,
	inicio: number?,
}

local pecas: { [Instance]: Peca } = {}

local function aplicar(p: Peca, progresso: number)
	local te, tp, tc = Revelacao.transparencias(progresso)
	for _, parte in p.esboco do
		parte.Transparency = te
	end
	for _, parte in p.pintado do
		parte.Transparency = tp
	end
	for _, parte in p.contorno do
		parte.Transparency = tc
	end
end

local function centro(p: Peca): Vector3?
	local raiz = p.raiz
	if raiz:IsA("Model") then
		return raiz:GetPivot().Position
	end
	local qualquer = p.esboco[1] or p.pintado[1]
	return if qualquer then qualquer.Position else nil
end

local function registrar(raiz: Instance)
	local p: Peca = {
		raiz = raiz,
		esboco = {},
		pintado = {},
		contorno = {},
		revelada = raiz:GetAttribute("JaRevelada") == true,
	}
	for _, d in raiz:GetDescendants() do
		if d:IsA("BasePart") then
			local papel = Revelacao.papel(d.Name)
			if papel == "Esboco" then
				table.insert(p.esboco, d)
			elseif papel == "Pintado" then
				table.insert(p.pintado, d)
			elseif papel == "Contorno" then
				d.CastShadow = false
				d.CanCollide = false
				d.CanQuery = false
				d.CanTouch = false
				table.insert(p.contorno, d)
			end
		end
	end
	for _, parte in p.pintado do
		parte.CanCollide = false -- quem colide é o esboço (fica sempre lá por baixo)
		parte.CanQuery = false
	end
	aplicar(p, if p.revelada then 1 else 0)
	pecas[raiz] = p
end

for _, raiz in CollectionService:GetTagged("Gravura") do
	registrar(raiz)
end
CollectionService:GetInstanceAddedSignal("Gravura"):Connect(registrar)
CollectionService:GetInstanceRemovedSignal("Gravura"):Connect(function(raiz)
	pecas[raiz] = nil
end)

local acumulado = 0
RunService.Heartbeat:Connect(function(dt)
	acumulado += dt
	local agora = os.clock()
	-- animações em curso: todo quadro
	for _, p in pecas do
		if p.inicio then
			local pr = Revelacao.progresso(math.max(agora - p.inicio, 0))
			aplicar(p, pr)
			if pr >= 1 then
				p.inicio = nil
			end
		end
	end
	-- procurar peças novas para pintar: 5 vezes por segundo basta
	if acumulado < 0.2 then
		return
	end
	acumulado = 0
	local personagem = Players.LocalPlayer.Character
	local raizCorpo = personagem and personagem:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not raizCorpo then
		return
	end
	for _, p in pecas do
		local c = centro(p)
		if c then
			local dist = (c - raizCorpo.Position).Magnitude
			if Revelacao.deveRevelar(dist, p.revelada) then
				p.revelada = true
				p.inicio = agora + Revelacao.atraso(dist)
			end
		end
	end
end)
