# Estruturas: modeladas à parte, com detalhe

Padrão pedido pelo dono: **toda estrutura é feita sozinha antes de ir para o mapa.** Assim dá
para caprichar no detalhe, aprovar pela ficha e depois só posicionar no mapa. Isso vale para
casas e também para os marcos de fora: montanha, farol, lago, ruína, ponte, navio...

**Toda estrutura conta uma história.** Antes de modelar, ela ganha um parágrafo: quem fez, o
que aconteceu ali e o que ficou para trás. Cada detalhe do modelo tem que servir a essa
história (o diário aberto, a caneca a mais, o sino que ainda toca). O texto vai na ficha.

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

## Marcos do mapa (refazer à parte, com história)

Os marcos do mapa hoje são rascunhos montados direto em `gerar_sucata.py`. Cada um vai ser
refeito em `assets/blender/estruturas_marcos.py` (lote 1) ou num arquivo próprio
`assets/blender/lote2_<nome>.py` ou `lote3_<nome>.py` (lotes 2 e 3) e só depois volta para o mapa.

**Nível de detalhe a partir do lote 2** (pedido do dono: "deixe mais detalhado"): as formas saem
de `assets/blender/detalhes.py` (tábua com ponta quebrada e prego, corda, corrente, pano rasgado,
rocha com linha d'água, peixe, barril, canhão, letreiro que dá para ler...). O casco de navio está em
`lote2_base.py`. Gerar: `<python com bpy> piratas/assets/blender/estruturas_lote2.py [--so=costelas]`.
Para conferir rápido enquanto modela: `--rapido --vistas=frente`.

O lote 3 (ruínas) usa o mesmo esquema em `estruturas_lote3.py [--so=rei]`, com as formas de alvenaria, arco,
coluna, hera, vela e tronco em `lote3_base.py`.

As malhas `Areia`, `Terreno` e `Fundo` são só o chão de apresentação: no mapa, quem manda é o
terreno da ilha. `Agua` e `Previa*` nem vão no FBX.

| Marco | Região | História (resumo) | Situação |
|---|---|---|---|
| **Farol da Vela Acesa** | Espinhaço | O faroleiro subiu numa noite de tempestade e nunca desceu, mas a luz continua acesa | lote 1 · **aprovado** |
| **Cume do Espinhaço** | Espinhaço | A montanha é a espinha de uma criatura do Fundo que caiu na Grande Quebra; mineiros raspam os ossos | lote 1 · **aprovado** |
| **Lagoa dos Afogados** | Mata | Uma vila afundou quando a água subiu; os teimosos moram em palafitas em cima dos próprios telhados | lote 1 · **aprovado** |
| **Costelas do Gigante** (o baleeiro Baleia-Mãe) + mastro cravado | Praia | O Porto foi feito com as tábuas dela; quem sobrevive prega o nome no pé do mastro | lote 2 · **aprovado** |
| **Naufrágio da Rainha das Marés** | Costa NO | O galeão não pagou o pedágio do Cobrador e foi partido em dois; o mastro caído virou ponte | lote 2 · **aprovado** |
| **Acampamento da família Anzol** + Rede do Céu | Costa O | Eles pescam o que cai do mar de cima e anotam tudo no quadro da cabana | lote 2 · **aprovado** |
| **Bateria do Leste** | Costa L | Alguém virou um canhão contra o Elevador do Cobrador e atirou; o forte foi largado no mesmo dia | lote 2 · **aprovado** |
| **Rei sem Cabeça** (estátua) | Cidade Afogada | A estátua dava uma ordem ao mar: pare. Os sobreviventes puxaram a cabeça até ela rolar; o arauto mora dentro dela e grita decretos pela boca | lote 3 · aguardando aprovação |
| **Palácio Caído** (de lado, com cúpula) | Cidade Afogada | Caiu inteiro no meio do baile; o mordomo serve o jantar toda noite na parede que virou chão, para um rei atrasado há 25 anos | lote 3 · aguardando aprovação |
| **Aqueduto da Nascente** (arcos e colunas afogadas) | Cidade Afogada | Um fio d'água doce cai do céu na ponta quebrada; a medidora risca no pilar até onde o mar subiu | lote 3 · aguardando aprovação |
| **Capela dos Caídos** | borda da Mata | O sino toca sozinho antes de alguém cair; cada caído tem uma vela, e a última, com "?", é a do jogador | lote 3 · aguardando aprovação |
| **Árvore Torta** (1ª fruta) | Mata | Quem come a fruta não nada mais e pendura nos galhos o que não vai usar: remo, boia, botas; os caroços ficam em potes com nome | lote 3 · aguardando aprovação |
| Elevador do Cobrador + cabine do pedágio | Pé da Cascata | — | lote 4 |
| Arena da bacia | Pé da Cascata | — | lote 4 |
| Moinho, torre de vigia, âncora gigante | entre regiões | — | lote 4 |
| Monte de Sucata | centro | — | lote 4 |
| Pontes do Rio Caído, placas, caverna | trilhas | — | lote 4 |
