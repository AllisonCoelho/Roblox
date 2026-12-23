# Mar do Fundo: a água animada

## Engenharia reversa: como os jogos de pirata do Roblox fazem o mar

Ninguém publicou como Blox Fruits, Grand Piece Online ou Vox Seas fazem a água. O que segue vem
do DevForum (desenvolvedores comparando técnicas e discutindo esses jogos) e do que dá para ver
jogando.

| Técnica | Como funciona | Quem usa (pelo que se vê) |
|---|---|---|
| Plano gigante com texturas que rolam | peças enormes cobrindo o mapa e 3 camadas de textura: azul base, brilho de onda mais lento e transparente, espuma branca por cima | estilo do Blox Fruits (palpite do DevForum) |
| Malha deformada por ossos (skinned mesh) | um plano com centenas de ossos que sobem e descem, seguindo a câmera | oceanos com ondas reais (GPO e similares) |
| EditableMesh com ondas de Gerstner | grade que segue a câmera; cada vértice é deslocado por várias ondas de Gerstner (cristas pontudas, vales largos); espuma nas cristas | oceanos novos e módulos abertos, como o Infinite Ocean |
| Relógio do servidor | todos os clientes calculam a mesma onda com `GetServerTimeNow()`, então barcos boiam igual para todo mundo | todos os que têm barco |

O que se repete em todos:
- cor por profundidade (turquesa no raso, azul fundo longe);
- espuma na costa;
- ondas menores perto da areia;
- horizonte liso ao longe.

## O nosso: Mar do Fundo

Peguei a estrutura (EditableMesh, Gerstner e relógio do servidor) e refiz no nosso estilo e na
nossa lore:

- **Facetado low-poly**, igual ao kit do Nexo: cada triângulo tem normal e cor próprias e as
  diagonais alternam em losango. Não usa textura rolando, então **não precisa de nenhum asset
  enviado**.
- **Anéis da Cascata**: a queda d'água empurra ondulações circulares que descem pelo Fundo e
  somem a 520 studs. A bacia fica branca de espuma, com faixas que pulsam.
- **Corrente**: o mar empurra para longe da Cascata (até 14 studs/s junto da queda). Serve depois
  para barcos e para quem cai na água.
- **Água nova da Nascente**: perto da Cascata o mar é mais claro e esverdeado, e escurece longe.
- **Costa viva**: faixas de espuma andam em direção à areia, e as ondas encolhem no raso. A
  profundidade vem do relevo da Sucata.

## Arquivos

| Arquivo | O que faz |
|---|---|
| `src/shared/Agua/Ondas.luau` | matemática pura: deslocamento, altura para boiar, espuma, cor, corrente e profundidade |
| `src/shared/Agua/ProfundidadeSucata.luau` | grade de profundidade (16 studs), gerada por `assets/roblox/gerar_profundidade.py` |
| `src/client/Agua.client.luau` | malha que segue a câmera, horizonte, respingo da Cascata e qualidade menor no celular |
| `testes/agua.luau` | 415 testes (rodar `luau piratas/testes/agua.luau` na raiz) |
| `docs/mockups/fonte/5_agua.html` | prévia em WebGL com a mesma matemática; o vídeo é `docs/mockups/5_agua_animada.mp4` |

## Desempenho

- Grade de 52×52 células de 10 studs no PC (36×36 de 14 studs no celular ou em qualidade baixa).
- Atualiza a 30 Hz no PC e a 20 Hz no celular.
- O horizonte é uma peça só.
- A malha não tem colisão. Nadar e boiar vão usar `Ondas.altura` no servidor.

## Falta testar no Studio

- `AssetService:CreateEditableMesh` precisa que a experiência permita EditableMesh, e o dono
  precisa cumprir os requisitos do Roblox para publicar com ela. Sem isso, o script cai para o
  horizonte liso, sem quebrar.
- Medir o tempo no MicroProfiler (no celular, principalmente) e, se precisar, baixar N.

## Fontes

- How was Blox Fruits water made so big?: https://devforum.roblox.com/t/how-was-blox-fruits-water-made-so-big/3421998
- Infinite Ocean (EditableMesh, 6 ondas de Gerstner, espuma nas cristas): https://devforum.roblox.com/t/infinite-ocean-v140-an-open-source-endless-scriptable-ocean-module-plus-a-studio-plugin-to-set-it-up/4906646
- How do I make realistic waves/infinite oceans in roblox?: https://devforum.roblox.com/t/how-do-i-make-realistic-wavesinfinite-oceans-in-roblox/3190929
- Optimized EditableMesh Ocean Project: https://devforum.roblox.com/t/optimized-editablemesh-ocean-project/3236817
- Making a skinned mesh ocean: https://devforum.roblox.com/t/making-a-skinned-mesh-ocean/1122587
- Seamless, endless, and performant custom water using skinned meshes and PBR: https://devforum.roblox.com/t/seamless-endless-and-performant-custom-water-using-skinned-meshes-and-pbr/832505
