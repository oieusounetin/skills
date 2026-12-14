# skills

Skills do Netin para o Claude (e outras IAs), organizadas por assunto. Cada skill é uma pasta com um `SKILL.md` (o manual que a IA lê primeiro) e, quando precisa, `scripts/`, `referencias/` e `exemplos/`.

| Pasta | Assunto |
|---|---|
| [`modelos/`](modelos/README.md) | Modelos 3D para Roblox (roupas, acessórios, props) |

## Como usar uma skill no Claude Code

Copie a pasta da skill para `~/.claude/skills/` (por exemplo `~/.claude/skills/roupa-r6-blender/`). Ela aparece na próxima sessão.

## Como acrescentar uma skill

Crie uma pasta dentro do assunto certo (ou um assunto novo na raiz), com um `SKILL.md` que comece com:

```
---
name: nome-da-skill
description: O que faz e quando usar.
---
```

e acrescente uma linha na tabela do `README.md` do assunto.
