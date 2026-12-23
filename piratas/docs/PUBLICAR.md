# Publicar o jogo de piratas pela main

O fluxo é o mesmo do Despertar: PR → revisão → merge na `main` → o CI publica na experiência privada →
o dono testa no jogo. **Hoje a `main` publica só o Despertar.** Falta ligar o jogo de piratas, em um place
separado.

| # | Passo | Quem | Situação |
|---|---|---|---|
| 1 | PR com o projeto, os FBX e a vitrine de teste | Claude (nuvem) | [PR 74](https://github.com/AllisonCoelho/Roblox/pull/74), aberto |
| 2 | Criar a experiência nova, subir os FBX e devolver `vitrine.rbxm` + os dois IDs (`PROMPT_PC.md`) | Claude do PC | não começou |
| 3 | No Creator Hub, na chave de API que o CI já usa: adicionar a experiência nova em `universe-places`, com escrita | dono | depois do passo 2 |
| 4 | Autorizar a mudança no workflow | dono | **pendente** |
| 5 | Aplicar o trecho abaixo em `.github/workflows/validate.yml` com os IDs do passo 2 | Claude (nuvem) | depois do 4 |

## Mudança proposta no workflow (NÃO aplicada)

Um job separado: se o de piratas falhar, o Despertar continua sendo publicado, e vice-versa. O segredo é o mesmo;
ninguém precisa ver a chave.

```yaml
  build-and-deploy-piratas:
    name: Construir e publicar o jogo de piratas (privado)
    runs-on: ubuntu-latest
    env:
      PIRATAS_UNIVERSE_ID: "<do passo 2>"
      PIRATAS_PLACE_ID: "<do passo 2>"
    steps:
      # baixar codigo e instalar Rojo: iguais aos do job do Despertar
      - name: Construir
        run: |
          mkdir -p dist
          rojo build piratas/default.project.json --output dist/piratas.rbxlx
      - name: Conferir que o destino nao e o Despertar
        run: test "$PIRATAS_PLACE_ID" != "112360499723635" && test "$PIRATAS_UNIVERSE_ID" != "10771776655"
      - name: Publicar
        if: ${{ github.event_name != 'pull_request' }}
        # mesmo curl do Despertar, com os IDs acima e dist/piratas.rbxlx
```

## O que aparece no jogo publicado

- O mar animado e as estruturas enfileiradas (a vitrine), cada uma com colisão, luzes e a troca lápis → tinta.
- O botão **Estruturas**, no canto esquerdo, leva direto a cada uma. O servidor confere o pedido (só nomes da
  lista, um por segundo). É ferramenta de teste: sai quando o mapa de verdade entrar.
