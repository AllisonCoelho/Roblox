--!strict
-- Prepara no Studio as estruturas importadas dos FBX (assets/roblox/estruturas_gravura/*.fbx) para o teste.
-- Ferramenta de bancada: fica no ServerStorage e nenhum script do jogo usa.
--
-- Barra de comandos do Studio, com o jogo PARADO (modo de edição), depois de importar os FBX:
--   require(game.ServerStorage.Ferramentas.Preparar).tudo()
--   require(game.ServerStorage.Ferramentas.Preparar).irPara("naufragio")   -- muda o lugar de nascer
--
-- O que faz com cada estrutura: junta as malhas num Model, corrige a escala pela medida conhecida, põe
-- material, cor do contorno, brilho dos vidros, colisão, luzes e a tag "Gravura", e enfileira tudo em
-- cima de uma plataforma. Pode rodar de novo à vontade: ele refaz a partir do que já está no Workspace.

local CollectionService = game:GetService("CollectionService")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")

local PASTA = "EstruturasTeste"
local ALTURA = 40 -- acima do Mar do Fundo, para as ondas não atrapalharem
local ESPACO = 60
local NANQUIM = Color3.fromRGB(61, 38, 20)
local LUZ = Color3.fromRGB(255, 184, 107)
local AREIA = Color3.fromRGB(222, 203, 160)
local AGUA = Color3.fromRGB(116, 150, 150)

local Preparar = {}

local function dados(): { any }
	local pasta = ServerStorage:FindFirstChild("Ferramentas") :: Instance
	return (require :: any)(pasta:FindFirstChild("Estruturas"))
end

-- Caixa alinhada aos eixos do mundo, contando a rotação de cada peça.
local function caixa(partes: { BasePart }): (Vector3, Vector3)
	local lo = Vector3.new(math.huge, math.huge, math.huge)
	local hi = -lo
	for _, p in partes do
		local m = p.Size / 2
		local cf = p.CFrame
		local x, y, z = cf.XVector, cf.YVector, cf.ZVector
		local e = Vector3.new(
			math.abs(x.X) * m.X + math.abs(y.X) * m.Y + math.abs(z.X) * m.Z,
			math.abs(x.Y) * m.X + math.abs(y.Y) * m.Y + math.abs(z.Y) * m.Z,
			math.abs(x.Z) * m.X + math.abs(y.Z) * m.Y + math.abs(z.Z) * m.Z
		)
		lo = lo:Min(cf.Position - e)
		hi = hi:Max(cf.Position + e)
	end
	return lo, hi
end

local function malhasDe(prefixo: string): { BasePart }
	local achadas: { BasePart } = {}
	for _, d in Workspace:GetDescendants() do
		if d:IsA("BasePart") and string.sub(d.Name, 1, #prefixo) == prefixo then
			table.insert(achadas, d)
		end
	end
	return achadas
end

local function bloco(nome: string, tamanho: Vector3, centro: Vector3, cor: Color3, pai: Instance): Part
	local p = Instance.new("Part")
	p.Name = nome
	p.Anchored = true
	p.Size = tamanho
	p.Position = centro
	p.Color = cor
	p.Material = Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.Parent = pai
	return p
end

-- CollisionFidelity e RenderFidelity só aceitam escrita com permissão de plugin: se o Studio negar, o
-- relatório avisa e o ajuste é feito na janela Properties.
local function tentar(p: Instance, propriedade: string, valor: any): boolean
	return (pcall(function()
		(p :: any)[propriedade] = valor
	end))
end

local function acabamento(p: BasePart, temEsboco: boolean): (string, boolean)
	p.Anchored = true
	p.Material = Enum.Material.SmoothPlastic
	p.Reflectance = 0
	local papel = string.match(p.Name, "_(%a+)$")
	if papel == "Contorno" then
		p.Color = NANQUIM
		tentar(p, "TextureID", "")
		p.CastShadow = false
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		return "contorno", true
	elseif papel == "Vidros" then
		p.Material = Enum.Material.Neon
		p.Color = LUZ
		p.CastShadow = false
		p.CanCollide = false
		return "vidros", true
	end
	p.Color = Color3.new(1, 1, 1) -- a cor vem da textura
	-- colide a peça que fica sempre lá: o esboço, ou a pintada quando não há esboço (interior e chão)
	local colide = papel == "Esboco" or not temEsboco
	p.CanCollide = colide
	p.CanQuery = colide
	if colide then
		return "colide", tentar(p, "CollisionFidelity", Enum.CollisionFidelity.PreciseConvexDecomposition)
	end
	tentar(p, "CollisionFidelity", Enum.CollisionFidelity.Box)
	return "pintado", true
end

local function preparar(d: any, x: number, pasta: Instance): (number, string)
	local partes = malhasDe(d.prefixo)
	if #partes == 0 then
		return x, `– {d.chave}: não importada`
	end
	local avisos: { string } = {}
	if #partes ~= d.malhas then
		table.insert(avisos, `vieram {#partes} malhas, eram {d.malhas}`)
	end
	local modelo = Instance.new("Model")
	modelo.Name = d.chave
	tentar(modelo, "ModelStreamingMode", Enum.ModelStreamingMode.Atomic)
	local temEsboco: { [string]: boolean } = {}
	for _, p in partes do
		p.Parent = modelo
		local base = string.match(p.Name, "^(.*)_Esboco$")
		if base then
			temEsboco[base] = true
		end
	end
	modelo.Parent = pasta

	-- escala: compara com a medida que saiu do Blender
	local lo, hi = caixa(partes)
	local t = hi - lo
	local rx, ry, rz = t.X / d.tamanho[1], t.Y / d.tamanho[2], t.Z / d.tamanho[3]
	local maior, menor = math.max(rx, ry, rz), math.min(rx, ry, rz)
	if maior / menor > 1.05 then
		table.insert(avisos, string.format("proporção estranha (x %.2f, y %.2f, z %.2f): eixo ou escala do importador", rx, ry, rz))
	end
	if math.abs(ry - 1) > 0.02 then
		modelo:ScaleTo(modelo:GetScale() / ry)
		table.insert(avisos, string.format("escala corrigida (estava %.3f vezes o tamanho certo)", ry))
	end

	-- lugar: a origem da estrutura vai para (origemX, ALTURA, 0)
	lo, hi = caixa(partes)
	local origem = Vector3.new(x + d.tamanho[1] / 2 - d.centro[1], ALTURA, 0)
	local alvo = origem + Vector3.new(d.centro[1], d.centro[2], d.centro[3])
	local mover = alvo - (lo + hi) / 2
	for _, p in partes do
		p.CFrame += mover
	end
	modelo.WorldPivot = CFrame.new(origem)

	local semColisao, semTextura = 0, 0
	for _, p in partes do
		local base = string.match(p.Name, "^(.*)_%a+$")
		local tipo, ok = acabamento(p, temEsboco[base :: string] == true)
		if not ok then
			semColisao += 1
		end
		if (tipo == "colide" or tipo == "pintado") and p:IsA("MeshPart") and p.TextureID == "" and not p:FindFirstChildOfClass("SurfaceAppearance") then
			semTextura += 1
		end
	end
	if semColisao > 0 then
		table.insert(avisos, `{semColisao} malhas sem CollisionFidelity precisa: ajustar em Properties`)
	end
	if semTextura > 0 then
		table.insert(avisos, `{semTextura} malhas sem textura: conferir a importação`)
	end

	-- luzes dos lampiões e velas (uma peça invisível com um Attachment por luz)
	if #d.luzes > 0 then
		local suporte = bloco("Luzes", Vector3.one, origem, LUZ, modelo)
		suporte.Transparency = 1
		suporte.CanCollide = false
		suporte.CanQuery = false
		suporte.CanTouch = false
		suporte.CastShadow = false
		for _, l in d.luzes do
			local a = Instance.new("Attachment")
			a.Position = Vector3.new(l[1], l[2], l[3])
			a.Parent = suporte
			local luz = Instance.new("PointLight")
			luz.Color = LUZ
			luz.Brightness = 1.4
			luz.Range = 18
			luz.Shadows = false -- ligar depois de medir o FPS
			luz.Parent = a
		end
	end

	-- chão: plataforma para quem não tem chão próprio; água lisa para quem tem mar
	local meio = Vector3.new(x + d.tamanho[1] / 2, 0, alvo.Z)
	local largura = Vector3.new(d.tamanho[1] + ESPACO, 0, d.tamanho[3] + ESPACO)
	if d.agua then
		local agua = bloco("AguaDeTeste", largura + Vector3.new(0, 0.4, 0), meio + Vector3.new(0, ALTURA + d.agua - 0.2, 0), AGUA, pasta)
		agua.Transparency = 0.35
		agua.CanCollide = false
		bloco("FundoDeTeste", largura + Vector3.new(0, 2, 0), meio + Vector3.new(0, ALTURA + math.min(d.agua - 4, d.centro[2] - d.tamanho[2] / 2) - 1, 0), AREIA, pasta)
	else
		bloco("Plataforma", largura + Vector3.new(0, 4, 0), meio + Vector3.new(0, ALTURA - 2, 0), AREIA, pasta)
	end

	modelo:SetAttribute("Jogador", origem + Vector3.new(d.jogador[1], d.jogador[2] + 0.5, d.jogador[3]))
	CollectionService:AddTag(modelo, "Gravura")
	local texto = if #avisos > 0 then "! " .. d.chave .. ": " .. table.concat(avisos, "; ") else `ok {d.chave}`
	return x + d.tamanho[1] + ESPACO, texto
end

-- Muda o ponto de nascer para o lado da estrutura.
function Preparar.irPara(chave: string)
	local pasta = Workspace:FindFirstChild(PASTA)
	local modelo = pasta and pasta:FindFirstChild(chave)
	local lugar = modelo and modelo:GetAttribute("Jogador")
	if not lugar then
		warn(`[Preparar] não achei a estrutura "{chave}"`)
		return
	end
	for _, d in Workspace:GetDescendants() do
		if d:IsA("SpawnLocation") then
			d:Destroy()
		end
	end
	local s = Instance.new("SpawnLocation")
	s.Name = "Nascer"
	s.Anchored = true
	s.Size = Vector3.new(4, 0.4, 4)
	s.Transparency = 0.6
	s.CanCollide = true
	s.Neutral = true
	s.Position = lugar :: Vector3
	s.Parent = pasta
	print(`[Preparar] você vai nascer em {chave}`)
end

function Preparar.tudo()
	local antiga = Workspace:FindFirstChild(PASTA)
	local pasta = Instance.new("Folder")
	pasta.Name = PASTA
	pasta.Parent = Workspace
	local x, primeira = 0, nil :: string?
	print("[Preparar] estruturas do teste:")
	for _, d in dados() do
		local novo, texto = preparar(d, x, pasta)
		if novo ~= x and not primeira then
			primeira = d.chave
		end
		x = novo
		print("  " .. texto)
	end
	if antiga then
		antiga:Destroy() -- as malhas já mudaram para a pasta nova; aqui sobram só plataformas e luzes
	end
	if primeira then
		Preparar.irPara(primeira)
	end
end

return Preparar
