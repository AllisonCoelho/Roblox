# Teste no Roblox Studio — roteiro para o Claude do PC

Objetivo: abrir pela primeira vez no Studio o que já existe do jogo de piratas (estruturas com a
gravura Carta Náutica, troca lápis → tinta e água animada) e anotar o que funciona, o que quebra
e quanto pesa. **Ainda não é o jogo:** não há mapa montado, combate nem loja.

O passo a passo completo, com a experiência nova e o PR de volta, está em `PROMPT_PC.md`. Este arquivo tem os
detalhes: medidas, ajustes de importação e o que olhar.

## Regras (valem para tudo aqui)

- **Place novo.** Nunca abrir, salvar nem publicar por cima do Despertar (Place 112360499723635).
  O teste roda num arquivo local, `piratas_teste.rbxl`, ou na experiência nova e privada do jogo de piratas.
- Só publicar na experiência nova, com o "ok" do dono. Não mexer em workflows, permissões ou segredos.
- Importar FBX envia as malhas e texturas para a conta do dono (é assim que o Studio funciona). Confirmar
  com o dono qual conta ou grupo usar antes de importar.
- Não inventar IDs de asset. Usar os que o Studio gerar.
- **Branch própria.** Os arquivos estão em `claude/ecstatic-thompson-utwjk6`, que é de outro agente: só ler.
  Resultado e correções vão numa branch nova, `claude/piratas-vitrine` (saída da `main`, se esta pasta já
  estiver lá).

## 1. Preparar

```bash
git fetch origin claude/ecstatic-thompson-utwjk6
```

```bash
git checkout -b claude/piratas-vitrine origin/claude/ecstatic-thompson-utwjk6
```

```bash
rojo serve piratas/default.project.json
```

1. Rojo 7.7.1 (o mesmo do repositório) e o plugin do Rojo no Studio.
2. No Studio: novo place **Baseplate**, apagar a baseplate, salvar como `piratas_teste.rbxl` e conectar o
   plugin do Rojo.
3. Conferir se apareceram `ReplicatedStorage.Piratas`, `ServerScriptService.Piratas`,
   `StarterPlayerScripts.Piratas` e `ServerStorage.Ferramentas`.

## 2. Primeiro teste: a água (sem importar nada)

Dar Play. Sem estruturas, o jogo cria sozinho uma jangada para nascer em (0, 14, 0).

- O mar aparece com ondas facetadas? Se só aparecer um plano liso, ver o Output: a mensagem
  `[Agua] EditableMesh indisponível` quer dizer que falta liberar as APIs de malha e imagem nas
  configurações da experiência (ou que a conta ainda não cumpre o requisito do Roblox).
- Anotar o FPS (Shift+F5) e o tempo do script no MicroProfiler (Ctrl+F6).

## 3. Importar as estruturas

Arquivos em `piratas/assets/roblox/estruturas_gravura/`. Vale importar em três levas:

| Leva | Arquivos | Por quê |
|---|---|---|
| **A** | `virado`, `popa`, `barraco`, `farol` | pequenas; mostram logo se escala, textura, contorno e interior funcionam |
| **B** | `costelas`, `naufragio`, `acampamento`, `bateria`, `espinhaco`, `lagoa` | grandes (até 55 malhas cada); servem para medir peso |
| **C** | `rei`, `palacio`, `aqueduto`, `capela`, `arvore` | lote 3 (até 67 malhas cada), ainda aguardando aprovação do dono: importar só se as levas A e B forem bem |

1. Importador 3D do Studio (Import 3D). Dá para escolher vários arquivos de uma vez e aplicar os mesmos
   ajustes a todos.
2. Ajustes: **Scale Unit = Stud**, **Anchored ligado**, **inserir no Workspace**, não juntar malhas (os
   nomes das peças são usados depois).
3. **Conferir a medida na janela antes de confirmar.** Se vier 100 vezes maior, trocar a unidade: acima de
   2048 studs o Roblox corta a peça e o preparador não consegue consertar.

| Estrutura | X × Y × Z (studs) | Malhas |
|---|---|---|
| virado | 65 × 17 × 25 | 9 |
| popa | 56 × 34 × 23 | 12 |
| barraco | 32 × 16 × 13 | 7 |
| farol | 36 × 64 × 32 | 12 |
| espinhaco | 180 × 75 × 126 | 19 |
| lagoa | 160 × 28 × 132 | 15 |
| costelas | 290 × 119 × 216 | 38 |
| naufragio | 230 × 69 × 184 | 43 |
| acampamento | 240 × 56 × 200 | 40 |
| bateria | 194 × 59 × 168 | 55 |
| rei | 184 × 119 × 168 | 40 |
| palacio | 190 × 70 × 160 | 54 |
| aqueduto | 214 × 73 × 154 | 52 |
| capela | 146 × 56 × 142 | 67 |
| arvore | 128 × 83 × 124 | 40 |

4. Com o jogo **parado**, na barra de comandos:

```lua
require(game.ServerStorage.Ferramentas.Preparar).tudo()
```

Ele junta as peças, corrige a escala, põe material, contorno, colisão, luzes e a tag `Gravura`, enfileira
tudo a 40 studs de altura e escreve um relatório no Output. Pode rodar de novo depois de cada leva. Se ele
avisar que faltou `CollisionFidelity`, selecionar as malhas `_Esboco` e as `_Pintado` de interior e chão
e pôr **PreciseConvexDecomposition** em Properties.

Para nascer ao lado de outra estrutura:

```lua
require(game.ServerStorage.Ferramentas.Preparar).irPara("naufragio")
```

Depois de mudar o código dos módulos, a barra de comandos pode guardar a versão velha: fechar e abrir o place.

## 4. O que olhar (com print de cada item)

| # | Pergunta | Onde |
|---|---|---|
| 1 | A escala bate com o boneco? A porta deixa passar sem agachar? | virado, popa |
| 2 | Dá para entrar, andar no piso e subir a escada? A colisão prende em algum lugar? | virado, popa, farol |
| 3 | As texturas vieram? As placas dão para ler? | acampamento, costelas |
| 4 | A hachura parece traço de perto (5–15 studs)? De longe (100+) ela chuvisca? | todas |
| 5 | O contorno a nanquim aparece só na borda? Alguma peça ficou toda escura? | todas |
| 6 | Lápis → tinta: nasce a lápis e pinta quando você chega a 70 studs? Pisca? | andar de uma para outra |
| 7 | Os lampiões acendem no lugar certo? (se estiverem espelhados, o eixo da importação mudou) | popa, acampamento |
| 8 | O sol entra pelas frestas das tábuas? | virado |
| 9 | A luz do papel (sépia e névoa) está boa ou escura demais por dentro? | popa, bateria |
| 10 | FPS e memória com a leva A e depois com a A + B, no PC e no emulador de celular | todas |

Metas para o item 10: 60 FPS no PC e 30 no celular. Se não der no celular, testar sem as malhas
`_Contorno` (elas dobram os triângulos) e anotar a diferença.

Na leva C, olhar também:

| # | Pergunta | Onde |
|---|---|---|
| 11 | Dá para entrar na cabeça do rei pela porta do pescoço, e no palácio pela janela? | rei, palacio |
| 12 | Os nomes nos potes, nas velas e as marcas de ano no pilar dão para ler? | arvore, capela, aqueduto |
| 13 | As folhas da copa e a hera viraram mancha escura por causa do contorno? | arvore, capela |

O aqueduto vem **sem a água que corre** (o fio que cai do céu, a calha e a roda): ela só existe no render e
ainda vai virar efeito no jogo. Não é defeito da importação.

## 5. Devolver o resultado

1. Desconectar o Rojo e salvar `Workspace.EstruturasTeste` (botão direito → Save to File) em
   `piratas/assets/roblox/vitrine.rbxm`. É esse arquivo que leva os IDs das malhas para o jogo publicado: o que
   fica só no Studio se perde na próxima publicação.
2. Criar `piratas/docs/RESULTADO_TESTE_STUDIO.md` com a tabela acima respondida, os números de FPS e memória, o
   relatório do preparador copiado do Output, os IDs da experiência nova e os prints em
   `piratas/docs/teste_studio/`.
3. Commit e push na branch nova e PR para a `main`. Com isso o outro agente corrige as malhas e as texturas na
   origem (Blender).

## O que foi verificado fora do Studio

- `luau piratas/testes/gravura.luau`, `agua.luau` e `vitrine.luau`: sem falhas.
- `rojo build piratas/default.project.json`: monta.
- O preparador rodou só num simulador simples das classes do Roblox. **Nada foi aberto no Studio ainda.**
