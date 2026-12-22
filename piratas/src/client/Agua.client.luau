--!strict
-- Mar do Fundo no cliente: malha facetada que segue a câmera e mexe com as Ondas.
--
-- Como funciona (o mesmo esquema dos mares dos jogos de pirata do Roblox, com o nosso visual):
--   1. Uma grade de N x N células (EditableMesh) fica centrada na câmera, presa a múltiplos da célula
--      para os triângulos não "escorregarem".
--   2. A cada passo, cada vértice recebe o deslocamento de Gerstner (Ondas.deslocamento) com o relógio
--      do servidor, e cada triângulo recebe normal e cor próprias (visual facetado low-poly).
--   3. As bordas da grade amortecem até a altura parada e encostam num plano grande liso: o horizonte.
--   4. Sem EditableMesh (ou em aparelho fraco), fica só o plano grande, com a cor do alto-mar.

local AssetService = game:GetService("AssetService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Agua = ReplicatedStorage:WaitForChild("Piratas"):WaitForChild("Agua")
local Ondas = require(Agua:WaitForChild("Ondas"))
local Grade = require(Agua:WaitForChild("ProfundidadeSucata"))

local celular = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
local qualidade = 10
pcall(function()
	qualidade = UserSettings():GetService("UserGameSettings").SavedQualityLevel.Value
end)
if qualidade == 0 then
	qualidade = 6 -- automático
end

local CELULA = celular and 14 or 10
local N = if celular or qualidade <= 3 then 36 elseif qualidade <= 6 then 48 else 52
local PASSO_FISICA = if celular then 1 / 20 else 1 / 30
local BORDA = 6 -- células de amortecimento na beirada
-- o horizonte fica abaixo do vale mais fundo das ondas, para nunca aparecer por dentro do mar
local FUNDO_HORIZONTE = Ondas.NIVEL - Ondas.AMPLITUDE_TOTAL - 1

local pasta = Instance.new("Folder")
pasta.Name = "MarDoFundo"
pasta.Parent = Workspace

-- horizonte: plano grande parado
local horizonte = Instance.new("Part")
horizonte.Name = "Horizonte"
horizonte.Anchored = true
horizonte.CanCollide = false
horizonte.CanQuery = false
horizonte.CanTouch = false
horizonte.CastShadow = false
horizonte.Material = Enum.Material.SmoothPlastic
horizonte.Size = Vector3.new(16000, 1, 16000)
horizonte.Color = Color3.new(Ondas.PALETA.fundo[1], Ondas.PALETA.fundo[2], Ondas.PALETA.fundo[3])
horizonte.Reflectance = 0.05
horizonte.Parent = pasta

local function relogio(): number
	return Workspace:GetServerTimeNow()
end

local function criarMalha(): any
	local ok, malha = pcall(function()
		return AssetService:CreateEditableMesh()
	end)
	if not ok or malha == nil then
		warn("[Agua] EditableMesh indisponível, usando só o horizonte:", malha)
		return nil
	end
	return malha
end

local malha = criarMalha()
local parte: MeshPart? = nil
local vertices: { number } = {}
local faces: { { number } } = {} -- {faceId, v1, v2, v3, normalId, corId}
local base: { Vector3 } = {}
local largura = N * CELULA

if malha then
	-- vértices compartilhados (posição), normal e cor próprias por triângulo (facetado)
	for j = 0, N do
		for i = 0, N do
			local p = Vector3.new(i * CELULA - largura / 2, 0, j * CELULA - largura / 2)
			base[#base + 1] = p
			vertices[#vertices + 1] = malha:AddVertex(p)
		end
	end
	local function idx(i: number, j: number): number
		return j * (N + 1) + i + 1
	end
	for j = 0, N - 1 do
		for i = 0, N - 1 do
			local a, b, c, d = idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)
			-- alterna a diagonal (padrão em losango, como o terreno do Nexo)
			local tris = if (i + j) % 2 == 0
				then { { a, d, c }, { a, c, b } }
				else { { a, d, b }, { b, d, c } }
			for _, t in tris do
				local face = malha:AddTriangle(vertices[t[1]], vertices[t[2]], vertices[t[3]])
				local n = malha:AddNormal(Vector3.yAxis)
				local cor = malha:AddColor(horizonte.Color, 1)
				malha:SetFaceNormals(face, { n, n, n })
				malha:SetFaceColors(face, { cor, cor, cor })
				faces[#faces + 1] = { face, t[1], t[2], t[3], n, cor }
			end
		end
	end
	-- dois vértices soltos fixam a caixa da malha (a MeshPart não muda de escala quando as ondas sobem)
	local margem = Ondas.AMPLITUDE_TOTAL * 1.5
	malha:AddVertex(Vector3.new(-largura / 2, -margem, -largura / 2))
	malha:AddVertex(Vector3.new(largura / 2, margem, largura / 2))

	local ok, resultado = pcall(function()
		return AssetService:CreateMeshPartAsync(Content.fromObject(malha))
	end)
	if ok and resultado then
		parte = resultado :: MeshPart
		local p = parte :: MeshPart
		p.Name = "Ondas"
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.CastShadow = false
		p.Material = Enum.Material.SmoothPlastic
		p.Reflectance = 0.08
		p.Size = p.MeshSize
		p.Parent = pasta
	else
		warn("[Agua] não deu para criar a MeshPart da água:", resultado)
		malha = nil
	end
end

local origem = Vector3.zero
local acumulado = 0
local profundidades: { number? } = {}
local ultimoCentro: Vector3? = nil

local function recalcularProfundidades()
	for k, p in base do
		local w = p + origem
		profundidades[k] = Ondas.profundidade(Grade, w.X, w.Z)
	end
end

local function amortecer(i: number, j: number): number
	local borda = math.min(i, j, N - i, N - j)
	return math.clamp(borda / BORDA, 0, 1)
end

local posicoes: { Vector3 } = {}
local alturas: { number } = {}

local function atualizar()
	if not malha or not parte then
		return
	end
	local t = relogio()
	for k, p in base do
		local w = p + origem
		local i = (k - 1) % (N + 1)
		local j = (k - 1) // (N + 1)
		local amort = amortecer(i, j)
		local dx, dy, dz = Ondas.deslocamento(w.X, w.Z, t, profundidades[k])
		-- a última volta da grade desce até o horizonte (saia), para não abrir fresta
		local y = if amort == 0 then FUNDO_HORIZONTE else Ondas.NIVEL + dy * amort
		local pos = Vector3.new(p.X + dx * amort, y, p.Z + dz * amort)
		posicoes[k] = pos
		alturas[k] = dy * amort
		malha:SetPosition(vertices[k], pos)
	end
	for _, f in faces do
		local a, b, c = posicoes[f[2]], posicoes[f[3]], posicoes[f[4]]
		local n = (b - a):Cross(c - a)
		if n.Y < 0 then
			n = -n
		end
		malha:SetNormal(f[5], n.Unit)
		-- cor pelo centro do triângulo
		local cx = (a.X + b.X + c.X) / 3 + origem.X
		local cz = (a.Z + b.Z + c.Z) / 3 + origem.Z
		local dy = (alturas[f[2]] + alturas[f[3]] + alturas[f[4]]) / 3
		local prof = profundidades[f[2]]
		local esp = Ondas.espuma(cx, cz, t, dy, prof)
		local r, g, bb = Ondas.cor(prof, esp, cx, cz)
		malha:SetColor(f[6], Color3.new(r, g, bb))
	end
end

RunService.RenderStepped:Connect(function(dt)
	local camera = Workspace.CurrentCamera
	if not camera then
		return
	end
	local foco = camera.CFrame.Position
	-- segue a câmera em passos de 2 células (o padrão em losango continua igual)
	local passo = CELULA * 2
	local centro = Vector3.new(
		math.floor(foco.X / passo + 0.5) * passo,
		0,
		math.floor(foco.Z / passo + 0.5) * passo
	)
	horizonte.Position = Vector3.new(centro.X, FUNDO_HORIZONTE - 0.5, centro.Z)
	if centro ~= ultimoCentro then
		ultimoCentro = centro
		origem = centro
		if parte then
			parte.CFrame = CFrame.new(centro)
		end
		recalcularProfundidades()
	end
	acumulado += dt
	if acumulado >= PASSO_FISICA then
		acumulado = 0
		atualizar()
	end
end)

-- respingo e névoa no pé da Cascata (textura padrão das partículas, nenhum asset externo)
local pe = Instance.new("Part")
pe.Name = "PeDaCascata"
pe.Anchored = true
pe.CanCollide = false
pe.CanQuery = false
pe.CanTouch = false
pe.Transparency = 1
pe.Size = Vector3.new(260, 4, 40)
pe.Position = Vector3.new(Ondas.CASCATA.x, Ondas.NIVEL + 2, Ondas.CASCATA.z + 10)
pe.Parent = pasta
local respingo = Instance.new("ParticleEmitter")
respingo.Name = "Respingo"
respingo.Color = ColorSequence.new(Color3.new(1, 1, 1))
respingo.LightEmission = 0.4
respingo.Transparency = NumberSequence.new({
	NumberSequenceKeypoint.new(0, 0.35),
	NumberSequenceKeypoint.new(1, 1),
})
respingo.Size =
	NumberSequence.new({ NumberSequenceKeypoint.new(0, 6), NumberSequenceKeypoint.new(1, 22) })
respingo.Lifetime = NumberRange.new(2, 4)
respingo.Speed = NumberRange.new(10, 26)
respingo.SpreadAngle = Vector2.new(35, 35)
respingo.Acceleration = Vector3.new(0, -6, 12)
respingo.Rate = if celular then 25 else 52
respingo.Parent = pe
