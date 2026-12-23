# Estéticas "fora da casinha" para o jogo

Todas as prévias usam a mesma vista do Porto dos Caídos. As camadas de luz, cor, normal e
distância vêm do Blender (`assets/blender/passes_estetica.py`), e cada estilo é aplicado por
pós-produção em `docs/mockups/fonte/esteticas.py`.

Folha com todas: `docs/mockups/6_esteticas.jpg`. Cada estilo em tamanho grande:
`docs/mockups/esteticas/`. **Não são prints do Roblox.**

O Roblox não aceita shader próprio. Por isso, cada estilo vem com o que precisa para ser feito lá:
- **cor e textura assadas no modelo**, pelo Blender (cor por vértice, textura, SurfaceAppearance);
- **contorno**, por casca invertida (uma cópia preta um pouco maior, virada para dentro) ou por
  `Highlight`;
- **iluminação**: `ColorCorrection`, `Atmosphere`, `Bloom`, materiais `Neon`, `Glass` e `Metal`.

## Os 8 estilos

| Estilo | A ideia | Como fica no Roblox | Viável |
|---|---|---|---|
| **Lata Pintada** | brinquedo de lata antigo: esmalte brilhante em poucas cores, tinta lascada mostrando o metal nas quinas, rebites. Casa com a lore: a ilha **Sucata** é feita do que caiu dos mares de cima | material Metal/Plastic com reflexo, cor por vértice chapada, textura de lascas e rebites assada nas quinas, contorno fino | ★★★★★ |
| **Carta Náutica** | o mundo inteiro parece um mapa antigo desenhado a nanquim, com papel envelhecido, hachura nas sombras e o mar em linhas onduladas | textura de hachura assada no modelo, ColorCorrection sépia, contorno por casca invertida; o mapa e a interface saem de graça no mesmo estilo | ★★★★ |
| **Papel Recortado** | ilhas de papel em camadas, cores chapadas, borda branca do corte e sombra entre as camadas | cores chapadas, textura de papel, casca branca no contorno, sombras fortes do sol | ★★★★ |
| **Massinha** | tudo de argila fofa, saturado, com a digital de dedo na superfície | malhas arredondadas e SurfaceAppearance com mapa normal de digitais | ★★★★ |
| **Xilogravura** | gravura japonesa: poucas tintas, contorno grosso e céu em faixas | paleta fixa de 8 cores, contorno grosso, céu com Skybox pintado | ★★★ |
| **Vitral** | cada faceta é um vidro colorido que brilha, separado por linhas de chumbo | material Glass/Neon, chumbo assado como textura nas arestas, Bloom | ★★★ |
| **Cianotipia** | planta azul de engenheiro: linhas brancas, curvas de nível e grade | ótimo para um modo "mapa" ou para a ilha do Cobrador; difícil de manter legível no jogo todo | ★★★ |
| **Risografia** | impressão em 3 tintas neon, com pontinhos e tinta fora do lugar | precisaria de pós-efeito de tela, que o Roblox não tem; só daria para assar em textura | ★★ |

## Recomendação

**Lata Pintada** no mundo e **Carta Náutica** na interface e no mapa:

- **Lata Pintada**: é a mais única, conta a história da Sucata sozinha e é a mais fácil de fazer
  bem no Roblox, porque usa materiais nativos e roda leve no celular.
- **Carta Náutica**: o mapa do mundo, as missões e os cartazes de procurado ficam como cartas
  antigas, o que combina com piratas.

Cada mar de cima pode ter um material próprio: lata no Fundo, papel, vidro e assim por diante.
Assim, cada degrau parece um mundo diferente.

## Referências

- Inked (papel e nanquim), Asterism (dioramas, massinha, papelão), Chronoscript (nanquim que
  escorre) e Kirby and the Rainbow Curse (massinha), entre outros: ver as fontes da conversa e
  https://gamesradar.com/best-indie-art-styles
- Cel shading e contorno no Roblox (casca invertida, Highlight, limites):
  https://devforum.roblox.com/t/are-there-efficient-methods-for-cel-shading-on-roblox/286761 e
  https://devforum.roblox.com/t/how-should-i-go-about-making-outlines-or-cel-shade-look/3533978
