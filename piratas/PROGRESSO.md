# PROGRESSO — Jogo de piratas: mares em degraus (título provisório)

Jogo de piratas em mundo aberto (navegar, lutar, comer frutas, evoluir), com nomes, personagens,
frutas e visual **originais**. O diferencial: os mares ficam empilhados em degraus e cada um
despeja água no de baixo em cascatas gigantes. Dá para subir por elas e cair delas.

## Regras deste jogo

- Fica só nesta pasta (`piratas/`), com o seu próprio projeto do Rojo (`piratas/default.project.json`).
  O `default.project.json` da raiz continua sendo o Despertar.
- **Place separado.** O CI atual (`.github/workflows/validate.yml`) publica só o Despertar no place
  `112360499723635` e não toca nesta pasta. O dono pediu o mesmo fluxo do Despertar (PR → `main` → jogo).
  Faltam a experiência nova, os IDs dos modelos e a autorização para mudar o workflow: ver `docs/PUBLICAR.md`.
- Nada de frutas, combate ou loja por enquanto: primeiro o mapa.
- **Estruturas sempre à parte** (pedido do dono): toda construção (casa, loja, farol, ponte,
  navio...) é modelada sozinha em `assets/blender/estruturas_*.py`, com detalhe, e
  renderizada em fichas para aprovação. Só depois de aprovada ela entra no mapa. Ver
  `docs/ESTRUTURAS.md`.
- **A maioria das casas tem interior explorável**: porta livre de pelo menos 4 × 7 studs,
  piso, móveis e luz. A ficha mostra a vista de dentro e uma vista em corte. As casas fechadas
  são exceção e ficam marcadas como "trancadas".

## Lore (resumo)

Havia um só mar, até a Grande Quebra partir o mundo em degraus. Tudo o que cai para no mar mais
baixo, o **Fundo**: navios, ruínas, pessoas. No topo dizem que existe a **Nascente**, de onde vem
toda a água e as frutas. Quem come uma fruta ganha um poder, mas o mar o puxa para baixo e ele
não consegue nadar.

## Etapas

| Etapa | Situação |
|---|---|
| 0. Mockups do mapa (vista de cima, corte lateral, conceito das regiões) | feito |
| 0b. Ilha Sucata modelada no Blender com o kit do Nexo (low-poly trabalhado) + renders | feito · **aguardando aprovação** |
| 0d. Estética do jogo: 8 estilos testados na mesma vista (ver `docs/ESTETICA.md`) | feito · dono escolheu **Carta Náutica** |
| 0e. Direção de arte "Diário do Cartógrafo" + telas-chave (ver `docs/DIRECAO_DE_ARTE.md`) | feito · **aprovada** (falta o nome do narrador) |
| 0f. Teste da gravura em 4 peças do Porto: textura assada, contorno, troca lápis → tinta (ver `docs/GRAVURA_TESTE.md`) | feito · **aguardando teste no Studio** |
| 0c. Água animada (Mar do Fundo): ondas, espuma, Cascata, corrente; código Luau + prévia em vídeo | feito · **aguardando avaliação** (falta testar no Studio) |
| 0g. Casas do Porto modeladas à parte, com interior (ver `docs/ESTRUTURAS.md`): Casco Virado, Casa da Popa, Barraco de Remendos | feito · aguardando teste no Studio |
| 0h. Marcos do mapa refeitos à parte, cada um com uma história (lote 1: Farol da Vela Acesa, Cume do Espinhaço, Lagoa dos Afogados) — `assets/blender/estruturas_marcos.py` | feito · **lote 1 aprovado** |
| 0h-2. Lote 2 de marcos, com detalhe bem maior: Costelas do Gigante, Naufrágio da Rainha das Marés, Acampamento da família Anzol, Bateria do Leste — `assets/blender/estruturas_lote2.py` + `detalhes.py` | feito, já com gravura · **lote 2 aprovado** |
| 0h-3. Lote 3 de marcos (Cidade Afogada e Mata): Rei sem Cabeça, Palácio Caído, Aqueduto da Nascente, Capela dos Caídos, Árvore Torta — `assets/blender/estruturas_lote3.py` + `lote3_base.py` | feito, já com gravura · **aguardando aprovação** · depois: lote 4 |
| 0i. Gravura Carta Náutica em tudo: as 15 estruturas assadas (FBX com Pintado/Esboço/Contorno em `assets/roblox/estruturas_gravura/`) e prévia da ilha inteira gravada (ver `docs/GRAVURA_ESTRUTURAS.md`) | feito · **aguardando aprovação e teste no Studio** |
| 0j. Roteiro de teste no Studio para o Claude do PC (`docs/TESTE_NO_STUDIO.md`) + preparador dos FBX (`ferramentas/Preparar.luau`) | pronto · **pode testar** |
| 0k. Vitrine publicável: `assets/roblox/vitrine.rbxm` (vem do Studio), botão Estruturas e prompt para o Claude do PC subir os 15 FBX (`docs/PROMPT_PC.md`, `docs/PUBLICAR.md`) | código pronto · **faltam os FBX no Roblox e a publicação** |
| 1. Projeto Rojo próprio + terreno em blocos de Sucata (tamanho e tempo de caminhada) | não começou |
| 2. Regiões, uma por vez: Porto → Praia → Mata → Cidade → Espinhaço → Pé da Cascata | não começou |
| 3. Desempenho: StreamingEnabled, peças reutilizáveis, teste no celular | não começou |

## Mockups (não são prints do Roblox)

- `docs/mockups/1_mapa_sucata.png` — ilha vista de cima, regiões, caminhos com distância e tempo
  andando (16 studs/s), escala.
- `docs/mockups/2_corte_lateral.png` — os mares em degraus, cascatas, subir (Elevador do
  Cobrador) e cair.
- `docs/mockups/3_regioes.png` — conceito de cada região: cores, pontos de referência e clima.
- Fontes editáveis em `docs/mockups/fonte/`. As medidas ficam em `fonte/layout.js` e vão
  virar os dados do terreno.

## Ilha no Blender (etapa 0b)

- Gerador: `assets/blender/gerar_sucata.py` (usa o mesmo kit do Nexo do Despertar:
  `assets/nexo/source/generate_nexo.py`). Saída: `assets/blender/sucata.blend` e os renders em
  `docs/mockups/blender/` (não são prints do Roblox).
- Relevo contínuo low-poly (sem blocos), cores pintadas por vértice, platôs com borda íngreme,
  falésias no nordeste e no oeste, rio sinuoso com pontes, praia em anel.
- Pesquisa aplicada (ver `docs/MAPA.md`): pontos de interesse a cada 20–30 s, marcos visíveis,
  camada de jogo no padrão Blox Fruits / Vox Seas (hub, faixas de nível, NPC de missão,
  acampamentos, chefes) e um kit de peças por bioma.
- Folha de comparação: `docs/mockups/4_comparacao_blox_vox.png`.

## Água (etapa 0c)

Ver `docs/AGUA.md`. Projeto Rojo próprio em `piratas/default.project.json` (outro place; a CI da
raiz não publica). Testes: `luau piratas/testes/agua.luau`.

## Medidas propostas da ilha Sucata

- Cerca de 2400 × 2000 studs. Sul → norte andando: ~2 min. Leste → oeste: ~2 min 30 s.
- Porto dos Caídos (sul, início) · Praia dos Destroços (sudeste) · Mata Encharcada (oeste) ·
  Cidade Afogada (leste, meio submersa) · Espinhaço (centro-norte, ~420 studs de altura, farol) ·
  Pé da Cascata (norte, chefe: o Cobrador).
- Mares: Fundo 0 · Mar das Correntes 900 · Mar dos Ventos Altos 1900 · Mar das Nuvens 3000 ·
  a Nascente (lenda) ~4200.

## Decisões em aberto

- Título do jogo.
- Cada mar num place próprio (queda = animação + teleporte; os mares de cima aparecem ao longe)
  ou tudo no mesmo place. Proposta: places separados, por desempenho.
- Nomes dos mares de cima (provisórios).

## Como abrir

Ainda não há projeto jogável. Os mockups abrem no navegador (`docs/mockups/fonte/*.html`).
