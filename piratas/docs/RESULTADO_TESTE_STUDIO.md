# Resultado do teste no Studio — modelos 3D no Roblox

Data: 23/12/2026. Feito por Claude no PC do dono, pelo Roblox Studio (versão `f4c79f07a7ec40d0`), Rojo 7.7.1.
Branch: `claude/piratas-vitrine`.

Regra seguida: só está marcado como **visto** o que apareceu funcionando na tela do Studio. O resto está
como **não testado**.

## Experiência

| | |
|---|---|
| Nome | Piratas (teste) |
| Dono | conta UmrnoobZz (sem grupo) |
| Visibilidade | privada ("disponível apenas para você") |
| Universe ID (GameId) | **10793601958** |
| Place ID | **95886522727413** |
| Segurança | "Permitir malha / Imagem de APIs" ligado e salvo |

O Despertar (Universe 10771776655, Place 112360499723635) não foi aberto, salvo nem publicado.

O place foi publicado a partir de `rojo build piratas/default.project.json --output piratas.rbxlx`.

## Importação dos FBX

Todos vieram de `piratas/assets/roblox/estruturas_gravura/`, com estes ajustes:

- Unidade de escala = Quadrícula (Stud)
- **Fator de escala = 0.01**: sem isso o FBX entra 100 vezes maior (ex.: farol 3620 × 6364 × 3210)
- Anchored ligado
- Inserir no Workspace
- Sem mesclar malhas
- Nomes mantidos

As medidas foram conferidas na janela de importação antes de confirmar:

| Leva | Estrutura | Medida na importação (studs) | Esperado | Polígonos | Resultado |
|---|---|---|---|---|---|
| A | virado | 65.45 × 17.40 × 25.47 | 65 × 17 × 25 | 76.100 | ok |
| A | popa | 55.81 × 33.75 × 23.24 | 56 × 34 × 23 | 116.544 | ok |
| A | barraco | 32.44 × 16.36 × 13.47 | 32 × 16 × 13 | 20.728 | ok |
| A | farol | 36.20 × 63.64 × 32.10 | 36 × 64 × 32 | 116.304 | ok |
| B | lagoa | 160.01 × 28.37 × 132.02 | 160 × 28 × 132 | — | ok |
| B | espinhaco | 180.05 × 74.94 × 126.45 | 180 × 75 × 126 | 215.696 | ok |
| B | bateria | 194.00 × 59.17 × 168.00 | 194 × 59 × 168 | 312.143 | ok, com ⚠ |
| B | acampamento | 240.00 × 56.36 × 200.00 | 240 × 56 × 200 | 385.726 | ok, com ⚠ |
| B | naufragio | 230.00 × 68.59 × 184.00 | 230 × 69 × 184 | 355.164 | ok, com ⚠ |
| B | costelas | 290.00 × 118.74 × 216.00 | 290 × 119 × 216 | 260.454 | ok, com ⚠ |

- Os 10 terminaram com status verde na fila de importação. Nenhum arquivo foi recusado.
- O ⚠ apareceu ao lado das dimensões nos modelos com mais de ~250 mil polígonos. Não abri o texto dele, e a importação passou mesmo assim.

### Leva C: não importada

Rei, palácio, aqueduto, capela e árvore não foram importados, por dois motivos:

- Não existem em `estruturas_gravura/`. Só há versão sem gravura em `piratas/assets/roblox/estruturas/`.
- `piratas/ferramentas/Estruturas.luau` não tem entrada para eles, então o `Preparar.tudo()` não os juntaria, não corrigiria a escala e não os colocaria em `EstruturasTeste`. Importados agora, ficariam soltos no Workspace e fora do `vitrine.rbxm`.

Elas já aparecem no menu "Estruturas" (`src/shared/Vitrine/Lista.luau`), mas o botão delas leva a um lugar vazio. Não testado.

## Relatório do preparador (Output, depois das levas A + B)

```
> require(game.ServerStorage.Ferramentas.Preparar).tudo()
[Preparar] estruturas do teste:
  ok virado
  ok popa
  ok barraco
  ok farol
  ok espinhaco
  ok lagoa
  ok costelas
  ok naufragio
  ok acampamento
  ok bateria
[Preparar] você vai nascer em virado
```

- Não veio aviso de `CollisionFidelity`.
- Depois do preparador, os 10 Models originais ficam vazios no Workspace (0 descendentes cada). Tudo ficou em `Workspace.EstruturasTeste` (Folder, 370 descendentes).

## vitrine.rbxm e place limpo

- `Workspace.EstruturasTeste` foi salvo com Rojo desconectado em `piratas/assets/roblox/vitrine.rbxm` (5.588.211 bytes).
- O rebuild de `piratas.rbxlx` (9.157.719 bytes) tem:
  - 250 MeshPart, todas com `MeshContent` = `rbxassetid://…`
  - `TextureContent`: 159 com `rbxassetid://…` e 91 `null` (peças sem textura própria)
- `piratas.rbxlx` foi aberto num Studio limpo, sem Rojo, e o Play foi feito:
  - **visto**: as estruturas aparecem com textura e luz
  - **visto**: o botão "Estruturas" abre a lista e teleporta (testado até "Costelas do Gigante")

## Tabela da seção 4 do TESTE_NO_STUDIO

| # | Pergunta | Resposta |
|---|---|---|
| 1 | Escala bate com o boneco? Porta sem agachar? | **Visto**: escala do boneco coerente com virado e popa. Nasci dentro do virado, em pé no piso, e saí pela abertura andando (S). A porta 4 × 7 da popa **não testada**. Andando para frente (W) dentro do virado, o boneco quase não se moveu, talvez preso em alguma coisa; não investiguei. |
| 2 | Entrar, andar no piso, subir escada? Colisão prende? | Piso do virado: **visto**, segura o boneco. Escada da popa e do farol: **não testado**. Possível trava ao andar para frente dentro do virado (ver item 1). |
| 3 | Texturas vieram? Placas legíveis? | Texturas: **visto**, aparecem em todas as estruturas olhadas (virado, popa, barraco, farol, naufrágio, acampamento, costelas). Placas do acampamento e das costelas de perto: **não testado** (só vistas de longe). |
| 4 | Hachura parece traço de perto? Chuvisca de longe? | **Não testado** com cuidado. Na vista de dentro do virado a hachura não ficou clara. |
| 5 | Contorno só na borda? Peça toda escura? | **Não testado** de perto. Nas vistas gerais nenhuma peça apareceu toda preta. |
| 6 | Lápis → tinta a 70 studs? Pisca? | **Não testado.** |
| 7 | Lampiões no lugar certo? | **Visto** na popa e no virado: acesos nas janelas e vigias, sem espelhamento aparente. Acampamento: luzes acesas na vista geral; posição exata não conferida. |
| 8 | Sol entra pelas frestas? | **Visto** dentro do virado: faixas claras perto do piso. Não confirmei se é sol pelas frestas ou reflexo. |
| 9 | Luz sépia/névoa por dentro? | Dentro do virado está quente e legível, não escuro demais. Popa e bateria por dentro: **não testado**. |
| 10 | FPS e memória | Ver abaixo. Emulador de celular: **não testado**. |

## FPS e memória (PC do dono, janela do Studio)

| Cena | Render | Física | Primitivas | Memória |
|---|---|---|---|---|
| Só o mar, antes das importações | 60 fps (3–4 ms) | 60 | 24 | — |
| Leva A | 60 fps (3,5 ms) | 60 | 72 | — |
| Leva A + B, dentro do virado | 59,1 fps (4,4 ms) | 60 | 152 | — |
| Place limpo, nas costelas | 60,6 fps (3,8 ms) | 59,9 | 299 | 2.717 MB (Developer Console, cliente do Play no Studio) |

O número de memória inclui o próprio Studio, por isso não serve como medida de celular.

## Água (teste feito antes das importações)

- Sem aviso `[Agua]` no Output. `MarDoFundo` foi criado com `Ondas`, `Horizonte` e `PeDaCascata`.
- **Visto**: a jangada e o botão "Estruturas" aparecem.
- **Problema visto**: a malha `Ondas` (EditableMesh) apareceu como um quadrado bege-acinzentado liso e uniforme, sem facetas nem ondas visíveis. O `Horizonte` aparece azul escuro.

## Falhas e avisos

1. **Leva C não importada**: os FBX não existem em `estruturas_gravura/` e o preparador não conhece essas estruturas (detalhes acima).
2. **Ondas lisas**: a água EditableMesh aparece lisa, sem ondas.
3. **Asset de tipo errado**: o Output repete `ContentId: rbxassetid://203785492 failed due to: Asset type does not match requested type (x2)` em todo Play e na abertura. O ID não aparece no código de `piratas/` (`git grep` vazio). Provavelmente vem do Studio ou de um padrão do Roblox, como céu ou personagem; não investiguei.
4. **Assets ainda processando**: depois de cada importação vieram centenas de linhas `ContentId: rbxassetid://… failed due to: No asset content representation found while do_not_fallback_to_baseline is set to true.` com os IDs recém-enviados. As malhas aparecem mesmo assim. Provavelmente são versões/LOD ainda processando no Roblox; conferir se somem no dia seguinte.
5. **Erro do SecurityController**: ao salvar a Segurança: `SecurityController Failed to parse secrets: Can't parse JSON`. A configuração foi salva assim mesmo.
6. **Modelos pesados**: ⚠ na importação de bateria, acampamento, naufrágio e costelas (de 260 a 386 mil polígonos cada).
7. **Possível trava no virado**: o boneco quase não andou para frente dentro dele (ver item 1 da tabela).
8. **Rojo desatualizado**: o plugin avisa que existe o Rojo 7.8.1. O projeto continua no 7.7.1.

## Não testado

- Leva C inteira
- Porta 4 × 7 da popa
- Escadas da popa e do farol
- Placas de perto
- Hachura de perto e de longe
- Contorno de perto
- Troca lápis → tinta a 70 studs
- Popa e bateria por dentro
- Emulador de celular (FPS e memória)
- Teste sem as malhas `_Contorno`
- `irPara("naufragio")` pela barra de comandos (só testei o teleporte pelo menu)
- Multiplayer
- Testes Luau (`piratas/testes/*.luau`): o Luau CLI não está instalado neste PC

## Prints (`piratas/docs/teste_studio/`)

| Arquivo | O que mostra |
|---|---|
| `01_agua_jangada.jpg` | mar (Ondas liso + Horizonte), jangada e botão Estruturas |
| `02_stats_so_mar.jpg` | estatísticas só com o mar |
| `03_leva_A_visao_stats.jpg` | vista geral da leva A com estatísticas |
| `04_virado_interior.jpg` | dentro do casco virado |
| `05_popa_barraco_farol.jpg` | fila popa, barraco, farol |
| `06_virado_exterior.jpg` | casco virado por fora |
| `07_A_B_stats_59fps.jpg` | levas A + B, estatísticas (59 fps) |
| `08_menu_estruturas.jpg` | menu Estruturas aberto |
| `09_naufragio.jpg` | Rainha das Marés (naufrágio) depois do teleporte |
| `10_acampamento.jpg` | Família Anzol (acampamento) depois do teleporte |
| `11_place_limpo.jpg` | `piratas.rbxlx` reconstruído, aberto limpo, em Play |
| `12_place_limpo_costelas_stats.jpg` | costelas no place limpo, com estatísticas |
| `13_console_memoria.jpg` | Developer Console com a memória do cliente |
