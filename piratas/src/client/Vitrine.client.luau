--!strict
-- Botão "Estruturas": lista da vitrine de teste para pular de uma estrutura para outra (celular e PC).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Lista = require(ReplicatedStorage:WaitForChild("Piratas"):WaitForChild("Vitrine"):WaitForChild("Lista")) :: any
local pedido = ReplicatedStorage:WaitForChild("VitrineIr") :: RemoteFunction

local PAPEL = Color3.fromRGB(237, 222, 186)
local TINTA = Color3.fromRGB(62, 39, 20)
local FONTE = Font.fromEnum(Enum.Font.Merriweather)

local tela = Instance.new("ScreenGui")
tela.Name = "Vitrine"
tela.ResetOnSpawn = false

local function botao(texto: string, tamanho: UDim2, pai: Instance): TextButton
	local b = Instance.new("TextButton")
	b.Size = tamanho
	b.BackgroundColor3 = PAPEL
	b.TextColor3 = TINTA
	b.FontFace = FONTE
	b.TextSize = 16
	b.Text = texto
	b.AutoButtonColor = true
	local borda = Instance.new("UIStroke")
	borda.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	borda.Color = TINTA
	borda.Thickness = 2
	borda.Parent = b
	b.Parent = pai
	return b
end

local abrir = botao("Estruturas", UDim2.fromOffset(120, 44), tela)
abrir.AnchorPoint = Vector2.new(0, 0.5)
abrir.Position = UDim2.new(0, 12, 0.3, 0)

local lista = Instance.new("ScrollingFrame")
lista.Visible = false
lista.Position = UDim2.new(0, 144, 0.08, 0)
lista.Size = UDim2.new(0, 236, 0.72, 0)
lista.BackgroundColor3 = PAPEL
lista.BackgroundTransparency = 0.15
lista.BorderSizePixel = 0
lista.ScrollBarThickness = 6
lista.ScrollBarImageColor3 = TINTA
lista.CanvasSize = UDim2.new()
lista.AutomaticCanvasSize = Enum.AutomaticSize.Y
lista.Parent = tela

local fila = Instance.new("UIListLayout")
fila.Padding = UDim.new(0, 8)
fila.HorizontalAlignment = Enum.HorizontalAlignment.Center
fila.SortOrder = Enum.SortOrder.LayoutOrder
fila.Parent = lista

local margem = Instance.new("UIPadding")
margem.PaddingTop = UDim.new(0, 8)
margem.PaddingBottom = UDim.new(0, 8)
margem.Parent = lista

abrir.Activated:Connect(function()
	lista.Visible = not lista.Visible
end)

local ocupado = false
for i, item in Lista.ordem do
	local b = botao(item.nome, UDim2.new(1, -24, 0, 44), lista)
	b.LayoutOrder = i
	b.Activated:Connect(function()
		if ocupado then
			return
		end
		ocupado = true
		b.Text = "indo..."
		local ok, resposta = pcall(function()
			return pedido:InvokeServer(item.chave)
		end)
		if ok and resposta == "ok" then
			lista.Visible = false
		elseif ok and resposta == "falta" then
			b.Text = "ainda não importada"
			task.wait(1.2)
		end
		b.Text = item.nome
		ocupado = false
	end)
end

tela.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
