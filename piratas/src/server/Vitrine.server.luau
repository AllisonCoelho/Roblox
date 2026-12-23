--!strict
-- Vitrine de teste: leva o jogador até uma das estruturas de Workspace.EstruturasTeste.
-- As estruturas vêm de assets/roblox/vitrine.rbxm (importadas e preparadas no Studio). Sem esse arquivo,
-- o jogo abre só com o mar e uma jangada para nascer. Sai do jogo quando o mapa de verdade entrar.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Lista = require(ReplicatedStorage:WaitForChild("Piratas"):WaitForChild("Vitrine"):WaitForChild("Lista")) :: any

local pasta = Workspace:FindFirstChild("EstruturasTeste")

if not Workspace:FindFirstChildWhichIsA("SpawnLocation", true) then
	local jangada = Instance.new("SpawnLocation")
	jangada.Name = "Jangada"
	jangada.Anchored = true
	jangada.Neutral = true
	jangada.Size = Vector3.new(30, 2, 30)
	jangada.Position = Vector3.new(0, 14, 0)
	jangada.Material = Enum.Material.WoodPlanks
	jangada.Color = Color3.fromRGB(150, 112, 74)
	jangada.Parent = Workspace
end

local pedido = Instance.new("RemoteFunction")
pedido.Name = "VitrineIr"

local ultimo: { [Player]: number } = {}

pedido.OnServerInvoke = function(jogador: Player, chave: unknown): string
	local agora = os.clock()
	if not Lista.valida(chave) or not Lista.liberado(agora, ultimo[jogador]) then
		return "recusado"
	end
	ultimo[jogador] = agora
	local modelo = pasta and pasta:FindFirstChild(chave :: string)
	local lugar = modelo and modelo:GetAttribute("Jogador")
	if typeof(lugar) ~= "Vector3" then
		return "falta"
	end
	pcall(function()
		jogador:RequestStreamAroundAsync(lugar, 5)
	end)
	local corpo = jogador.Character
	if not corpo or not corpo.PrimaryPart then
		return "recusado"
	end
	corpo:PivotTo(CFrame.new(lugar + Vector3.new(0, 4, 0)))
	return "ok"
end

Players.PlayerRemoving:Connect(function(jogador)
	ultimo[jogador] = nil
end)

pedido.Parent = ReplicatedStorage
