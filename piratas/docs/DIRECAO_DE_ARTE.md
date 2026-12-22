# Direção de arte: Carta Náutica — "o Diário do Cartógrafo"

**Decisão do dono (dez/2026):** o jogo inteiro tem a estética de carta náutica, como uma história
sendo contada.

Prévias em `docs/mockups/carta/`, geradas por `docs/mockups/fonte/carta.py`.
**Não são prints do Roblox.**

## A ideia

O jogo é o **diário de bordo de um cartógrafo** que está desenhando o mundo enquanto você o
explora. Tudo o que aparece na tela é tinta sobre papel. A história é contada por esse
narrador, em frases curtas, como anotações nas margens.

| No jogo | Na carta |
|---|---|
| lugar que você ainda não viu | **esboço a lápis** sobre o papel, com "?" no nome |
| você chega num lugar | o **nanquim espalha** a partir de você, com respingos |
| lugar explorado | nanquim e **aquarela** (verde do mato, ocre da areia, azul aguado do mar) |
| o caminho que você fez | **tracejado vermelho**, como em mapa de tesouro |
| região nova | **abertura de capítulo**: página dupla com ilustração e texto do narrador |
| inimigo forte ou chefe | primeiro aparece como **desenho de margem** ("Aqui há monstros") |
| morrer | a tinta **borra** e a página volta ao último ponto desenhado |
| noite | papel à luz de vela: mais escuro, com a tinta dourada brilhando |

## Regras visuais

1. **Duas tintas:** nanquim sépia (contorno e hachura) e vermelho (o jogador, o perigo, o
   lacre). Azul só aguado, nunca forte.
2. **Papel sempre visível:** céu e fundo são papel envelhecido, não céu azul. O céu tem nuvens
   desenhadas em traço.
3. **Sombra é hachura,** não escurecimento: quanto mais escuro, mais linhas cruzadas.
4. **Mar em linhas:**
   - linhas paralelas à costa e pontilhado no raso;
   - números de sondagem de profundidade, nos mapas;
   - as ondas do Mar do Fundo continuam, só que desenhadas em traço.
5. **Letra de cartógrafo:**
   - serifada itálica nos textos;
   - versal ornamentada nos títulos;
   - nada de fonte "de jogo".
6. **Interface de papelaria:**
   - a vida é uma linha de nanquim;
   - as missões são bilhetes presos com alfinete;
   - o minimapa é uma rosa dos ventos;
   - os avisos chegam em fita de pergaminho.

## O narrador

Ele fala em **frases curtas** nos momentos certos:
- ao chegar num lugar novo;
- ao achar um segredo;
- antes de um chefe;
- quando você morre.

Exemplos:
- "Ninguém nasce no Porto dos Caídos. Todo mundo cai nele."
- "Os cascos viraram casas. Quem cai, fica. Quase sempre."
- "A Cascata tem dono. E o dono cobra."

O nome do cartógrafo fica em aberto. Ideias: **Tinteiro**, **o Velho Bússola**, **Mão-de-Pena**.

## Como fazer no Roblox (sem shader próprio)

O Roblox não aceita shader de pós-processo. Então a gravura vai **pintada nos próprios
modelos**, pelo Blender:

- **Textura de gravura assada:** o Blender pinta, em cada modelo, a hachura, a aquarela e o
  contorno. É o mesmo processo das prévias, só que gravado na textura (UV) em vez de na tela.
- **Contorno:** casca invertida, uma cópia escura um pouco maior virada para dentro. Fica
  para modelos e personagens perto da câmera.
- **Iluminação:**
  - sol fraco e luz ambiente alta, para a gravura não "sumir" na sombra;
  - `ColorCorrection` em sépia e `Atmosphere` cor de papel, para o fundo virar papel;
  - um Skybox de papel com nuvens desenhadas.
- **Lápis × nanquim:** cada região tem duas versões de textura, esboço e pintada. O cliente
  troca as texturas por região, conforme você explora, com um efeito de tinta espalhando
  feito com partículas e fade. Não há revelação por pixel, o que deixa leve no celular.
- **Mar:** a mesma malha de ondas (`Ondas.luau`), com as cores trocadas para papel aguado e as
  cristas em linhas de nanquim.
- **Interface:** imagens próprias (pergaminho, alfinete, rosa dos ventos), enviadas pelo dono;
  nenhum ID é inventado.

## Próximos passos

1. O dono aprova estas telas e escolhe o nome do narrador.
2. Assar a textura de gravura num conjunto pequeno de peças: uma casa de casco, uma árvore,
   uma rocha e o chão do Porto. Depois testar no Studio, para ver se a gravura se lê bem no
   Roblox e no celular.
3. Só então aplicar na ilha inteira, região por região.
