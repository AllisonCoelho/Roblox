--!strict
-- Teste da gravura: peças com a tag "Gravura" começam a lápis e viram tinta quando o jogador chega perto.
--
-- Cada peça é um Model (ou Folder) com 3 MeshParts importadas do FBX:
--   <Nome>_Esboco   textura a lápis (aparece de começo)
--   <Nome>_Pintado  textura aquarela + nanquim
--   <Nome>_Contorno casca invertida escura (sem textura)
-- Uma estrutura inteira pode ser um Model só, com várias peças. Interior e chão vêm sem _Esboco:
-- a versão pintada deles aparece desde o começo e é ela que colide.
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
	caixa: CFrame?,
	metade: Vector3,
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

-- Distância do jogador até a caixa da estrutura (ela não anda, então a caixa é medida uma vez só).
local function distancia(p: Peca, ponto: Vector3): number?
	local caixa = p.caixa
	if not caixa then
		return nil
	end
	local l = caixa:PointToObjectSpace(ponto)
	return Revelacao.distanciaCaixa(l.X, l.Y, l.Z, p.metade.X, p.metade.Y, p.metade.Z)
end

local function medir(raiz: Instance, p: Peca)
	if raiz:IsA("Model") then
		local caixa, tamanho = raiz:GetBoundingBox()
		p.caixa, p.metade = caixa, tamanho / 2
		return
	end
	local parte = p.esboco[1] or p.pintado[1]
	if parte then
		p.caixa, p.metade = parte.CFrame, parte.Size / 2
	end
end

local function registrar(raiz: Instance)
	local p: Peca = {
		raiz = raiz,
		esboco = {},
		pintado = {},
		contorno = {},
		caixa = nil,
		metade = Vector3.zero,
		revelada = raiz:GetAttribute("JaRevelada") == true,
	}
	local temEsboco: { [string]: boolean } = {}
	for _, d in raiz:GetDescendants() do
		if d:IsA("BasePart") and Revelacao.papel(d.Name) == "Esboco" then
			temEsboco[Revelacao.base(d.Name)] = true
		end
	end
	for _, d in raiz:GetDescendants() do
		if d:IsA("BasePart") then
			local papel = Revelacao.papel(d.Name)
			if papel == "Esboco" then
				table.insert(p.esboco, d)
			elseif papel == "Pintado" and temEsboco[Revelacao.base(d.Name)] then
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
	medir(raiz, p)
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
		local dist = if p.revelada then nil else distancia(p, raizCorpo.Position)
		if dist then
			if Revelacao.deveRevelar(dist, p.revelada) then
				p.revelada = true
				p.inicio = agora + Revelacao.atraso(dist)
			end
		end
	end
end)
