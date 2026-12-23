# Gravura em todas as estruturas e prévia do mapa

Depois do teste em 4 peças (`GRAVURA_TESTE.md`), a gravura Carta Náutica foi aplicada em todas
as estruturas feitas à parte: as 3 casas do Porto, os 3 marcos do lote 1, os 4 do lote 2 e os 5 do lote 3. A
ilha inteira ganhou uma prévia da gravura.

Prévias (render do Blender, **não são prints do Roblox**): `mockups/gravura/`.

## Estruturas (prontas para o Roblox)

`assets/blender/gravar_estruturas.py` abre os `.blend` salvos por `estruturas_porto.py`,
`estruturas_marcos.py`, `estruturas_lote2.py` e `estruturas_lote3.py` e, em cada malha:

1. desdobra a UV (margem pequena, porque as estruturas têm milhares de ilhas) e mede a
   densidade real em pixels por stud;
2. assa cor do vértice, luz, oclusão e posição no mundo (1024², o máximo que o Roblox usa);
3. monta papel + aquarela (com a própria cor do vértice) + hachura pela posição no mundo +
   nanquim nos vincos fundos;
4. faz o esboço a lápis (só nas peças de fora; o interior não precisa da revelação);
5. faz a casca de contorno (0,1 stud; 0,3 nas rochas grandes). No lote 2, a espessura acompanha a
   finura de cada pedaço (de 0,025 stud nas cordas e letras até o valor cheio nas tábuas): com 0,1 em
   tudo, a rede de pesca virava um borrão e as placas não davam para ler.

Nos lotes 2 e 3 as texturas assadas ficam em cache (`assets/blender/cache_gravura/`, fora do Git). Com
`--reusar`, o script refaz só contorno, FBX e prévias, sem assar de novo.

Mudanças em relação ao teste, depois de olhar o Barraco:

- **Luz assada sem sombra projetada.** O sol do jogo anda (dia e noite). Por isso, se a
  sombra fosse assada, ela ficaria parada e brigaria com a sombra de verdade. A textura guarda
  só o volume (o lado de costas para a luz ganha hachura). A sombra é do Roblox.
- **Menos nanquim nos vincos.** Nas casas de tábua, cada fresta virava um traço e a peça
  ficava escura. Agora o nanquim só entra nas dobras fundas, porque o contorno já desenha as
  bordas.
- **Bake suavizado.** A luz e a oclusão passam por uma média 7×7 dentro das ilhas da UV (tira
  o ruído do bake sem borrar a hachura).
- **Passo da hachura pela densidade:** o mínimo é 0,9 stud e ela sempre tem ~7 pixels por
  linha.

Saída: `assets/roblox/estruturas_gravura/<chave>.fbx`. Cada malha vem como
`<Estrutura>_<Peça>_Pintado`, `_Esboco` (menos o Interior) e `_Contorno`, com as texturas
embutidas. Os vidros e lampiões (`_Vidros`) vêm sem gravura (no Roblox: Neon ou Glass). A
água da lagoa não vai no FBX (vira água do Roblox). As texturas soltas ficam em
`assets/roblox/estruturas_gravura/<chave>/` (só casas e lote 1; nos lotes 2 e 3 elas vão apenas embutidas
no FBX, para não dobrar o tamanho do repositório). O chão de apresentação (`Areia`,
`Terreno`, `Fundo`) vem só com a versão pintada. No lote 3, o que fica dentro do palácio (`Salao`, `Lustre`,
`Trono`, `Retratos`) vem sem esboço, como o `Interior`, e as esculturas, troncos e muros grandes têm
contorno de 0,18 stud.

Regras que entraram no lote 3 (valem para os próximos):

- **Letras, peças pequenas (até 2,6 studs), tábuas finas de placa e fundos escuros ficam sem hachura.** Menores que
  o passo da hachura, eles só ficavam riscados e as placas não davam para ler.
- **Por dentro, a hachura é mais leve**, porque a luz é pouca.
- **A copa e a fruta da Árvore Torta têm a tinta mais carregada:** o papel amarelo apagava o roxo, e ela precisa ser
  vista de longe.
- `--refazer=Interior,Casa --vistas=dentro` reassa só essas peças e só essas vistas; o resto vem do cache.

A água que corre no lote 3 (o fio que cai do céu, a calha e a roda do aqueduto) é a peça `PreviaAgua`: só
aparece no render e não vai no FBX. No jogo ela será efeito próprio.

Para importar, siga o passo a passo do `GRAVURA_TESTE.md` (tag `Gravura` no Model,
`SmoothPlastic`, cor do contorno 61, 38, 20).

## Mapa (só prévia)

O mapa ainda é rascunho (`Regioes` tem 400 mil faces), então não dá para assar textura nele.
`assets/blender/gravar_mapa.py` faz a mesma receita em cima de passes do render (cor,
posição, normal, oclusão, luz com e sem sombra), pixel a pixel:

- hachura pela posição no mundo, em faixas de passo (0,9 / 1,8 / 3,6... studs) escolhidas pela
  distância, para nunca ficar mais fina que ~7 pixels;
- nanquim onde a profundidade pula ou a normal vira (contorno em tela);
- mar em papel azulado com linhas paralelas, como nas cartas antigas;
- vinheta de papel envelhecido.

Quando cada estrutura entrar no mapa, ela entra já assada (pelo `gravar_estruturas.py`). O
terreno vai ganhar textura por pedaço (chunk de até 20 mil triângulos) quando o mapa for
fechado.

## Ainda não testado

Nada foi aberto no Studio. É preciso ver:
- se o contorno de 0,1 stud aparece no celular;
- se a troca lápis → tinta funciona em estruturas com muitas malhas;
- o FPS com as 3 versões de cada malha (o contorno dobra os triângulos).
