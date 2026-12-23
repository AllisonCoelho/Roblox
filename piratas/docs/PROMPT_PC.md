# Prompt para o Claude do PC: subir os modelos 3D

O dono copia o bloco abaixo e cola no Claude Code do computador que tem o Roblox Studio.

```text
Você está no repositório AllisonCoelho/Roblox. Tarefa: subir para o Roblox todos os modelos 3D do jogo de
piratas (15 arquivos FBX) e devolver por PR o arquivo com os IDs, para o jogo ser publicado pela main.

Antes de tudo
- Leia CLAUDE.md, piratas/PROGRESSO.md e piratas/docs/TESTE_NO_STUDIO.md.
- git fetch origin. Se origin/main já tiver piratas/docs/PROMPT_PC.md, saia da main; senão, saia de
  origin/claude/ecstatic-thompson-utwjk6. Crie a branch claude/piratas-vitrine.
- NUNCA abra, salve ou publique por cima do Despertar (Universe 10771776655, Place 112360499723635).
- Não mexa em .github/workflows, permissões nem segredos. Não leia nem mostre chaves. Não invente IDs.

1. Experiência nova
- Pergunte ao dono em qual conta ou grupo criar. Os modelos precisam ficar no MESMO dono da experiência,
  senão as malhas não carregam para os jogadores.
- Rode: rojo build piratas/default.project.json --output piratas.rbxlx
- Abra piratas.rbxlx no Studio e, com o "ok" do dono, publique como EXPERIÊNCIA NOVA e PRIVADA chamada
  "Piratas (teste)". Confira na tela que não é o Despertar.
- Em Experience Settings > Security, ligue "Enable Mesh / Image APIs" (a água animada usa).
- Anote o Universe ID e o Place ID.

2. Subir os FBX (pasta piratas/assets/roblox/estruturas_gravura/)
- Use o Import 3D do Studio, nesta ordem, conferindo cada leva antes da próxima:
  A: virado, popa, barraco, farol
  B: costelas, naufragio, acampamento, bateria, espinhaco, lagoa
  C: rei, palacio, aqueduto, capela, arvore
- Scale Unit = Stud, Anchored ligado, inserir no Workspace, sem juntar malhas e sem renomear nada.
- Confira a medida com a tabela do TESTE_NO_STUDIO.md antes de confirmar.
- Se o Studio recusar um arquivo (tamanho, moderação ou malha), anote o nome e o erro exato e siga com os
  outros. Não simplifique nem edite a malha: a correção é feita no Blender, pelo outro agente.

3. Preparar (jogo parado, barra de comandos)
  require(game.ServerStorage.Ferramentas.Preparar).tudo()
- Guarde o relatório do Output. Se pedir CollisionFidelity, ajuste em Properties e rode de novo.

4. Guardar os IDs no repositório
- Desconecte o Rojo. No Explorer, botão direito em Workspace > EstruturasTeste > Save to File, em
  piratas/assets/roblox/vitrine.rbxm (a pasta inteira, um arquivo só).
- Rode o rojo build de novo e confira que piratas.rbxlx tem MeshContent e TextureContent com rbxassetid.
- Abra esse arquivo novo num Studio limpo e dê Play: as estruturas aparecem? O botão "Estruturas" leva até elas?

5. Testar e devolver
- Responda a tabela da seção 4 do TESTE_NO_STUDIO.md em piratas/docs/RESULTADO_TESTE_STUDIO.md, com FPS,
  memória, o relatório do preparador e prints em piratas/docs/teste_studio/.
- No mesmo arquivo, escreva o Universe ID e o Place ID da experiência nova e a lista do que falhou.
- Commit, push e PR para a main com o título "Piratas: modelos 3D no Roblox". Não faça o merge.
- Só diga que algo funciona se você viu funcionando no Studio. O que não testou, liste como não testado.
```

## O que volta

- `piratas/assets/roblox/vitrine.rbxm`: as 15 estruturas prontas, com os IDs das malhas e texturas. O
  `piratas/default.project.json` já procura esse arquivo; sem ele, o jogo abre só com o mar e uma jangada.
- O Universe ID e o Place ID do jogo novo, que faltam para ligar a publicação (ver `PUBLICAR.md`).
