# Estruturas: modeladas à parte, com detalhe

Padrão pedido pelo dono: **toda estrutura é feita sozinha antes de ir para o mapa.** Assim dá
para caprichar no detalhe, aprovar pela ficha e depois só posicionar no mapa.

## Fluxo

1. **Modelar** em `assets/blender/estruturas_<lugar>.py`, uma função por estrutura. A peça
   fica na origem, com a porta para −X e o chão em z = 0. Escala: 1 unidade = 1 stud, e o
   jogador mede 5 studs.
2. **Renderizar a ficha** em `docs/mockups/estruturas/`:
   - `frente` e `tras` (3/4, com um boneco de 5 studs para dar escala);
   - `detalhe` (porta, janela ou cômodo);
   - `dentro` (do ponto de vista do jogador, na porta) e `corte` (metade de fora tirada só no
     render), quando a estrutura tem interior.
   A ficha montada (`ficha_<estrutura>.jpg`) junta as vistas, as medidas e os triângulos.
3. **O dono aprova**, ou pede ajustes, pela ficha.
4. **Exportar** para `assets/roblox/estruturas/<estrutura>.fbx`, em malhas separadas que viram
   MeshParts:
   - `Casco` (paredes e telhado), `Conves` (andar de cima, quando precisa), `Interior`,
     `Aderecos` (barris, varal... opcionais no mapa) e `Vidros` (o que brilha: janela, fogo,
     lampião, com material Neon ou emissivo).
   - Nenhuma malha passa de **20 mil triângulos**, o limite de uma MeshPart. Quando passa,
     ela é dividida.
5. **Entrar no mapa:** o `gerar_sucata.py` importa a função da estrutura aprovada e a posiciona.
   Depois de aprovada, a estrutura ganha a textura de gravura (ver `GRAVURA_TESTE.md`).

## Regras para interior explorável

- Porta livre de pelo menos **4 × 7 studs**, com a folha aberta para dentro e encostada.
- Pé-direito de pelo menos **7 studs** onde o jogador anda (a câmera em terceira pessoa
  precisa de espaço).
- Degraus de no máximo **1,2 stud** de altura; escada com 4 studs de largura.
- Piso de verdade (tábuas), luz própria (lampião = `PointLight` no Roblox) e pelo menos 4
  móveis ou objetos contando a história de quem mora ali.
- **Colisão no Roblox:** as MeshParts ficam com `CanCollide = false`. Quem colide são Parts
  invisíveis simples (piso, paredes, degraus), que são mais leves e não prendem o jogador. Na
  hora de montar no Studio, a ficha diz onde ficam.
- **Frestas entre as tábuas são de propósito** (decisão do dono): o sol e a lua entram em
  faixas de luz. No script, a regulagem é `FRESTA` (≈ 0,1 stud; 0 fecha). No Roblox, isso
  funciona com `Lighting.Technology = Future`, que já é o do projeto, e com as MeshParts
  fazendo sombra (`CastShadow = true`). A colisão invisível não deixa ninguém passar pela
  fresta.
- Casas sem interior ficam como **trancadas** (porta fechada com cadeado). São exceção.

## Estruturas feitas

| Estrutura | Lugar | Interior | Ficha |
|---|---|---|---|
| Casco Virado (moradia do pescador) | Porto | sim, 1 cômodo | `mockups/estruturas/ficha_virado.jpg` |
| Casa da Popa (sobrado) | Porto | sim, térreo + escada + camarote | `mockups/estruturas/ficha_popa.jpg` |
| Barraco de Remendos | Porto | não (trancado) | `mockups/estruturas/ficha_barraco.jpg` |

Gerar de novo: `<python com bpy> piratas/assets/blender/estruturas_porto.py [--so=virado]` e
depois `python3 piratas/docs/mockups/fonte/fichas.py`.
