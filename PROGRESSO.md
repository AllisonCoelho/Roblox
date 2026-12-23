# PROGRESSO — Despertar: Aura RNG (PAUSADO em 22/12/2026)

> Este jogo está **pausado e arquivado**. Tudo o que estava pronto está no branch
> `arquivo/despertar-aura-rng` e na tag `despertar-aura-rng-pausado-2026-12-22`.
> O repositório passa a hospedar também um jogo novo, numa pasta separada (ver o fim deste
> arquivo). O jogo novo **nunca** publica no place do Despertar.

## O que é

Aura RNG de anime original no Roblox (Luau + Rojo 7.7.1). O jogador gira para despertar auras
(67 originais + exclusivas de evento), evolui a força, explora o Nexo (hub 3D), enfrenta
criaturas no Corredor dos Perdidos, duela na Arena do Trono e participa do evento Despertar do
Sol.

- Experiência **privada** de testes: Universe `10771776655`, Place `112360499723635`.
  A `main` publica automaticamente nela (`.github/workflows/validate.yml`).
- Experiência pública: **não configurada**.
- Save: DataStore `Despertar_v1`.

## O que está pronto (no código, testado fora do Studio)

| Sistema | Onde ler mais |
|---|---|
| Sorteio de auras (67 originais, pesos normalizados, sorte, anúncios), Índice, Inventário | `docs/despertar/PROBABILIDADES-V2.md`, `CATALOGO_67_AURAS_ORIGINAIS.md` |
| Pontos de Aura, Pontuação, Evoluir (nível, fluxo, sorte), Transcendência | `PONTOS_DE_AURA.md`, `ITENS-TRANSCENDENCIA.md` |
| Nexo 3D (praça, Núcleo, 6 lugares, carregamento progressivo), ciclo dia/noite, drops no mapa | `NEXO-3D.md`, `CARREGAMENTO_MAPA.md`, `CICLO_E_DROPS.md` |
| Corredor dos Perdidos (6 fases, criaturas, chefes, Fragmentos) | `CORREDOR.md` |
| Pets/Ecos e Núcleos, Equipamento e acessórios, Artefatos e Forja | `ECOS.md`, `EQUIPAMENTO.md` |
| Arena do Trono: Primeiro Soberano, x1, Trono do Servidor, Rankeada com ranking global, combate de turno reativo | `ARENA.md`, `COMBATE_REATIVO.md` |
| Incursões (desligadas no momento) | `INCURSOES.md`, `INCURSOES_2.md` |
| Auras com VFX próprio (Gear 5, Monarca, Caudas, 67 originais) + camada extravagante por raridade | `PRESENCA-ANIME.md`, `EFEITOS_AURAS.md` |
| Ataques automáticos da aura: 14 poderes por família | `ATAQUES_AURA.md` |
| Evento Despertar do Sol (Titã de Borracha, baús, Gear 5), música ambiente procedural | `EVENTO_SOL.md` |
| NPCs no estilo boneco do Roblox (Lume, Titã, estátua) | `NPCS.md` |
| Tutorial guiado da Lume, HUD menor no celular | `TUTORIAL.md` |
| Primeiros 5 minutos: abertura de 8 s com logo, 1º giro Raro, trilha do caminho, estátua da Gear 5 | `PRIMEIROS_MINUTOS.md` |
| Loja, passes, produtos, assinatura (IDs ainda vazios) | `MONETIZACAO.md` |

Último estado conferido: `python3 testes/rodar.py` → **5270 testes, 0 falhas**;
`rojo build default.project.json` → ok.

## O que falta

### PR aberto que não chegou à `main`
- **#72 Primeiros 5 minutos** (`claude/primeiros-5-minutos`): está incluído no branch de arquivo,
  mas não foi mesclado na `main`.

### Só o dono pode fazer (Creator Hub / Studio)
- Subir `assets/ui/abertura/logo_despertar.png` e `frase_gear5.png` e pôr os IDs em
  `src/shared/Dados/ImagensUI.luau`.
- Criar 9 Game Passes, 14 Developer Products e a Assinatura do Nexo; pôr os IDs
  (`Monetizacao.luau`, `Cosmeticos.luau`). Lista completa em `docs/despertar/PENDENCIAS.md`.
- Ligar Servidores Privados; "Enable Studio Access to API Services"; conferir se as
  Mesh/Image APIs (EditableMesh) estão permitidas.
- Importar `Senbonzakura.rbxm` (`assets/roblox/AuraAssets/`) e, opcionalmente, os MeshParts
  publicados do Nexo (`assets/roblox/NexoMalhas/`, ver `CARREGAMENTO_MAPA.md`).
- Decidir licença ou adaptação dos nomes de anime antes de qualquer lançamento público.

### Playtest real (nada abaixo foi testado no Studio)
Evento do Sol, NPCs boneco, efeitos das auras, ataques automáticos, primeiros 5 minutos,
loja/ProcessReceipt, desempenho com vários jogadores e no celular.

## Próximos passos (quando voltar)
1. Mesclar o #72 (ou partir do branch de arquivo).
2. Fazer o checklist do dono acima e o playtest.
3. Corrigir o que aparecer no playtest.
4. Depois: mapa AFK, ranking diário das Incursões, Aparência Alternativa nas auras com VFX
   próprio, preparação para lançamento público.

## Estrutura dos arquivos (Despertar)

```
default.project.json        projeto Rojo do Despertar (o CI publica ESTE)
src/shared/                 regras puras e dados (Dados/*.luau), Remotos, Tema, Config
src/server/                 Main.server.luau, Servicos/ (Dados, Sorteio, EventoSol...),
                            Arena/, Corredor/, Incursoes/, Mundo/ (Nexo), NPCs/
src/client/                 Main.client.luau, Nexo.client.luau, UI/ (App, HUD, Telas/),
                            Mundo/ (Nexo3D, Auras, Criaturas, EventoSol, Boneco...)
assets/                     geradores do Blender (*/source/*.py), prévias, FBX,
                            assets/roblox/ (templates salvos do Studio), assets/ui/ (PNGs)
testes/                     rodar.py + logica.luau (testes do luau puro), mapa.py
docs/despertar/             toda a documentação por sistema
tools/studio/               scripts de apoio para a Command Bar do Studio
.github/workflows/          testes.yml (testes) e validate.yml (publica a main no place privado)
```

## Como abrir o projeto

1. Instalar Rojo 7.7.1 (há `foreman.toml`) e o plugin do Rojo no Roblox Studio.
2. No terminal, na pasta do repositório: `rojo serve default.project.json`.
3. No Studio, abrir o place privado (`112360499723635`), conectar o plugin do Rojo e dar Play.
   (Ou gerar um arquivo: `rojo build default.project.json --output build.rbxlx` e abrir.)
4. Testes: `python3 testes/rodar.py` (precisa do `luau` no PATH).

## Como voltar para o jogo antigo

```bash
git fetch origin
git checkout arquivo/despertar-aura-rng          # estado completo, com o #72
# ou exatamente o ponto do arquivamento:
git checkout despertar-aura-rng-pausado-2026-12-22
rojo serve default.project.json
```

---

# Jogo novo (em andamento)

Jogo de piratas em mundo aberto com mares em degraus e cascatas. Fica na pasta `piratas/` e
num place separado (o CI não publica esta pasta). Progresso em **`piratas/PROGRESSO.md`**.
