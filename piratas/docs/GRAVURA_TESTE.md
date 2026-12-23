# Teste da gravura em 4 peças do Porto

Antes de pintar a ilha inteira, testamos a direção de arte Carta Náutica em 4 peças: a casa de
casco, a árvore, a rocha e um pedaço do chão do Porto. A pergunta é uma só: **a gravura assada
na textura se lê bem no Roblox, de perto, de longe e no celular?**

Prévia (render do Blender, **não é print do Roblox**): `mockups/7_gravura_nas_pecas.jpg`.
Esquerda = esboço a lápis (como a peça nasce); direita = pintada (depois que você passa perto).

## O que foi feito

- `assets/blender/gravura_teste.py` gera as peças com as mesmas funções do mapa
  (`gerar_sucata.py` e o kit do Nexo), desdobra a UV e assa 4 camadas no Blender: cor, luz do
  sol, oclusão e posição no mundo. Depois monta a gravura em numpy:
  - papel com grão e manchas;
  - aquarela leve, puxada para uma paleta curta (mato, madeira, pedra, areia, terra);
  - hachura em 3 direções, mais densa quanto mais escuro. Ela é calculada pela posição no
    mundo, então as linhas não quebram nas costuras da UV e têm sempre o mesmo passo
    (cerca de 0,9 stud);
  - vincos em nanquim onde a oclusão é forte;
  - versão "esboço": só papel e traço de lápis falhado.
- **Contorno:** casca invertida (cópia inflada 0,35 stud e virada para dentro), cor de nanquim.
  No Roblox a face de trás some sozinha, então só a borda aparece.
- **Troca lápis → tinta:** `src/client/Gravura.client.luau` com as regras em
  `src/shared/Gravura/Revelacao.luau`. Peça a menos de 70 studs pinta em 1,2 s, com as mais
  perto primeiro. O pintado entra por cima do esboço, e o esboço só some no fim, para nunca
  abrir buraco. Depois de pintada, a peça não volta a ser lápis.
- **Luz de papel** em `default.project.json`: sol fraco, ambiente alto, `ColorCorrection`
  sépia (`PapelSepia`) e `Atmosphere` cor de papel (`NevoaDePapel`).
- Testes: `luau piratas/testes/gravura.luau` (326 testes, 0 falhas).

## Arquivos para importar (`assets/roblox/gravura_teste/`)

| Arquivo | Conteúdo | Textura |
|---|---|---|
| `casa.fbx` | `CasaDeCasco_Pintado`, `_Esboco`, `_Contorno` | 1024² |
| `arvore.fbx` | `Arvore_Pintado`, `_Esboco`, `_Contorno` | 1024² |
| `rocha.fbx` | `Rocha_Pintado`, `_Esboco`, `_Contorno` | 512² |
| `chao.fbx` | `ChaoDoPorto_Pintado`, `_Esboco`, `_Contorno` (64 × 64 studs) | 1024² |

As texturas vão embutidas no FBX e também soltas (`*_pintado.png`, `*_esboco.png`), caso o
importador não as pegue.

> O roteiro completo e atualizado, com as estruturas de verdade, está em `TESTE_NO_STUDIO.md`.

## Passo a passo no Studio (dono)

1. Abrir o place de teste do jogo novo (**nunca** o place do Despertar). Sincronizar com
   `rojo serve piratas/default.project.json` para carregar os scripts e a luz.
2. Para cada FBX: **Avatar/Home → Import 3D** (3D Importer). Na janela:
   - escala 1 stud = 1 unidade; manter a hierarquia; importar texturas;
   - confirmar que vieram 3 MeshParts com os nomes `_Pintado`, `_Esboco` e `_Contorno`.
3. Colocar cada peça importada num `Model` e dar a tag **`Gravura`** no Model (Tag Editor ou
   Properties → Tags).
4. Em cada MeshPart:
   - `Material = SmoothPlastic`, `Reflectance = 0`;
   - se a textura não veio, colar o asset da PNG certa em `TextureID` (enviada pelo Asset
     Manager; usar o ID que o Studio der, sem inventar);
   - no `_Contorno`: `Color` = marrom nanquim (61, 38, 20) e `TextureID` vazio. O script já
     desliga sombra e colisão.
5. Espalhar as peças perto do spawn, umas a 30 studs e outras a 150, e dar Play.
6. Ver a troca: chegar perto deve pintar as peças de perto antes das de longe.

## O que olhar no teste

- **Leitura da hachura:** de perto (5 a 15 studs) ela deve parecer traço, não ruído. De longe
  (100+ studs), deve virar um tom médio, sem "chuviscar" (moiré). Se chuviscar, a próxima
  versão engrossa as linhas ou cria uma textura de longe com hachura mais larga.
- **Sombra dupla:** a sombra já está desenhada na textura. Se a sombra do Roblox escurecer
  demais, baixar `Lighting.Brightness` ou desligar `CastShadow` das peças pequenas.
- **Contorno:** espessura certa de perto? Some de longe? Ficou algum buraco na casa?
- **Celular:** abrir pelo app (ou Device Emulator) e ver o FPS com o MicroProfiler
  (Ctrl+F6). São 3 malhas por peça. Se pesar, o contorno vira opcional no celular.
- **Troca lápis → tinta:** a transição tremula (z-fighting) enquanto as duas versões estão
  visíveis? Se tremular, o pintado ganha uma escala de 1,01 só durante a troca.

## Ainda não testado

Nada disto foi aberto no Studio. Os FBX saíram do Blender e só foram vistos lá.
