# Ilha Sucata: construção do mapa

## Pesquisa e o que veio para o nosso mapa

### 1. Estrutura de mapa de mundo aberto (DevForum, tutoriais de mapa)

- **Os pontos de interesse são a espinha do mapa.** Eles são planejados antes e os caminhos ligam
  um ao outro.
  - No nosso: 6 regiões e 12 mini-locais (Monte de Sucata, torre de vigia, capela, moinho,
    naufrágio, bateria de canhões, acampamento de pescadores, caverna, rochedos, ilhota,
    pontes, placas). Sempre há algo a cada 20–30 s de caminhada.
- **Marcos visíveis de longe** orientam o jogador.
  - No nosso: a cascata, o farol, o mastro gigante, o Monte de Sucata, a cúpula do palácio e as
    árvores gigantes.
- **Mapa grande não é mapa imersivo**, então precisa de densidade.
  - No nosso: preenchimento em manchas (arbustos, pedras, tufos, sucata, palmeiras) e
    clareiras livres.

### 2. Estrutura de jogo (Blox Fruits e Vox Seas)

- **Cada ilha é uma faixa de nível.**
  - No nosso, cada região é uma faixa: Praia 1–10, Mata 10–25, Cidade 25–45, Espinhaço 45–70 e
    Pé da Cascata 70–90.
- **Ilha inicial como hub**, com spawn, cais e lojas (armas, frutas, barcos, ferreiro).
  - No nosso: o Porto dos Caídos, com praça de spawn e 4 lojas.
- **Missão, 2 grupos de inimigos e 1 chefe por ilha.**
  - No nosso: um posto com "!", 2 acampamentos em clareiras planas e uma arena de chefe por
    região.

### 3. Construção de mundo (modelagem)

- **Um bioma forte por ilha**, com paleta e kit de peças próprios. No nosso, cada região ganha o
  seu kit:

  | Região | Kit de peças |
  |---|---|
  | Mata | samambaias, cogumelos, troncos caídos, pedras com musgo |
  | Cidade | entulho de colunas e blocos |
  | Espinhaço | pedras e ossos |
  | Pé da Cascata | pedras molhadas e estalagmites |
  | Campo | feno, cercas e flores |

- **Silhueta primeiro**: peças grandes e legíveis, maiores que o jogador (o boneco de 5 studs
  aparece nos renders para dar a escala).
- **Terreno em platôs e falésias**, não chão plano:
  - 4 platôs com borda íngreme;
  - falésias no nordeste e no oeste;
  - praia em anel no resto da ilha.
- **Peças modulares repetidas**: cascos, barris, caixotes, rochas e colunas. No Roblox, elas
  viram as mesmas MeshParts reaproveitadas, o que ajuda no desempenho.

### 4. Aparência estilo Vox Seas: ferramentas e caminho até o Roblox

O que dá a "cara" de mapas como os do Vox Seas no Roblox:

- **Terreno liso do Roblox** (Smooth Terrain), em vez de peças: grama, areia, rocha e lama, com a
  grama de decoração ligada (`Terrain.Decoration`) e as cores dos materiais ajustadas
  (`Terrain:SetMaterialColor`).
- **Iluminação Future** com `Atmosphere` (névoa e luz de horizonte), `Bloom`, `ColorCorrection` e
  `SunRays`.
- **Malhas estilizadas** com sombreamento liso para prédios, rochas e árvores. Muitas peças iguais
  reaproveitadas (as mesmas MeshParts).
- **Água do terreno** (Terrain Water), com cor e transparência próprias, e a cascata com partículas
  de névoa.

O que eu tenho para fazer isso:

| Ferramenta | Uso |
|---|---|
| Blender (`gerar_sucata.py`) | relevo, malhas dos prédios e da vegetação, prévias |
| Exportação para o Roblox (`--roblox`) | `assets/roblox/sucata_heightmap.png` (1 pixel = 4 studs, altura de −50 a 450) e `assets/roblox/sucata_materiais.png` (grama, areia, rocha, terra, mata, pedra, água) |
| Luau + Rojo | script que lê os dados e escreve o terreno com `Terrain:WriteVoxels`, materiais por região, iluminação e atmosfera |

O importador de heightmap do Studio também serve: 1 pixel = 4 studs, até 4096 px.

Este repositório não guarda nenhum asset de terceiros; os modelos são nossos.

## Fontes

- Ruski's Tutorial #5 – How to Design an Open World Map:
  https://devforum.roblox.com/t/ruskis-tutorial-5-how-to-design-an-open-world-map/3554962
- Mad Studio map layout design guidebook:
  https://devforum.roblox.com/t/mad-studio-map-layout-design-guidebook/1246963
- Environmental art (Creator Docs): https://create.roblox.com/docs/tutorials/curriculums/environmental-art
- Blox Fruits maps and islands: https://www.pockettactics.com/blox-fruits/maps
- Vox Seas map guide: https://progameguides.com/roblox/vox-seas-map-guide-all-islands-bosses-level-requirements/
- Vox Seas islands (bioma, clima e inimigos por ilha): https://www.mobilegamer.com.br/en/vox-seas-map
- Terreno (Creator Docs): https://create.roblox.com/docs/parts/terrain
- Large-Scale Roblox Terrain: the ultimate guide: https://devforum.roblox.com/t/large-scale-roblox-terrain-the-ultimate-guide/405672
- Using Blender to generate properly scaled heightmaps: https://devforum.roblox.com/t/using-blender-to-generate-properly-scaled-heightmaps-from-a-mesh/382209

Os mapas e os assets de Blox Fruits e de Vox Seas **não** foram copiados: veio só a estrutura.
