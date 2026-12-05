# Git README Studio

Cards em SVG para o README do perfil do GitHub, com temas, gerados a partir dos dados públicos de qualquer usuário.

> Status: **etapa 3**: API com os 9 temas + estúdio web, num container só. Falta o deploy.

## Para quem quer o card no perfil

Não precisa de conta, token nem servidor. Abra o estúdio (a página inicial do serviço), digite seu usuário, escolha o tema e clique em **Copiar**. Ou monte o link na mão e cole no `README.md` do seu repositório de perfil (`seu-usuario/seu-usuario`):

```markdown
![GitHub stats](https://SEU_DOMINIO/api/card?user=SEU_USUARIO&theme=matrix_8bit)
```

| Parâmetro | Valores | Padrão |
|---|---|---|
| `user` | login do GitHub (obrigatório) | |
| `theme` | jogos: `matrix_8bit`, `neon_sunset`, `rpg`, `arcade`, `scifi_hud`, `tcg_card`, `football_manager` · corporativos: `fluent`, `material` | `matrix_8bit` |
| `mode` | `dark`, `light` (só `fluent` e `material` mudam) | `dark` |
| `hide` | lista separada por vírgula: `commits,prs,issues,stars,forks,repos,followers,streak,age,languages,top_repos,avatar` | |
| `custom_title` | assinatura ou título curto (até 24 caracteres), ex.: `BK` | depende do tema |

Os nomes da especificação original continuam aceitos: `gta_vi` → `neon_sunset`, `ms_fluent` → `fluent`, `google_material` → `material`.

### Sem depender do servidor (GitHub Actions)

Copie [`examples/update-readme-stats.yml`](examples/update-readme-stats.yml) para `.github/workflows/` do seu repositório de perfil e use `![GitHub stats](./stats.svg)` no README. O workflow roda uma vez por dia com o token automático do GitHub, sem configurar nenhum segredo. Ele conta só a atividade pública.

## Endpoints

| Rota | O que faz |
|---|---|
| `GET /api/card` | Card do usuário. Em caso de erro (usuário inexistente, limite do GitHub) devolve um SVG de erro no próprio tema, nunca imagem quebrada. |
| `GET /api/demo?theme=` | Card com um perfil de exemplo, sem chamar o GitHub (galeria do estúdio). |
| `GET /api/visitor.svg?theme=` | Badge "Radar ativo // visitante de: cidade, UF - país". Só funciona em páginas web: dentro de um README o GitHub busca as imagens pelo proxy dele (camo), então o IP visto é o do GitHub. O IP não é armazenado. |
| `GET /api/themes` | Lista de temas, modos e métricas ocultáveis. |
| `GET /api/health` | Status e quantidade de tokens configurados. |
| `GET /api/docs` | Documentação interativa (OpenAPI). |

## Hospedar (self-hosted / Coolify)

A única configuração é o token do GitHub:

1. Crie um token *fine-grained* em <https://github.com/settings/personal-access-tokens> com acesso **Public repositories** e **nenhuma permissão**.
2. Defina `GITHUB_TOKEN` (no Coolify: *Environment Variables*; localmente: `.env` na raiz, veja `.env.example`).
3. `docker compose up -d --build` → estúdio em `http://localhost:8000` e API em `/api/...`.

A imagem (`Dockerfile` na raiz) compila o estúdio React e o serve junto com a API: é um container só.

Se o domínio passa pelo proxy do Cloudflare, defina também `BEHIND_CLOUDFLARE=true` (senão o radar e o limite por IP veem o IP do Cloudflare em vez do visitante).

Para uso público com muito tráfego, use `GITHUB_TOKENS=tok1,tok2,...`: as consultas revezam entre os tokens e pulam o que estiver no limite.

Sem token o serviço também sobe, mas usa a API REST sem autenticação (60 consultas/hora por IP do servidor) e os números são aproximados: streak e atividade vêm dos eventos públicos dos últimos ~90 dias, e as linguagens são estimadas pelo tamanho dos repositórios.

### Como o serviço se protege no uso público

- Cache de 3 h por usuário (`CACHE_TTL_SECONDS`) e `Cache-Control` de 2 h no card, que o proxy do GitHub respeita.
- Limite por IP **só para consultas novas** ao GitHub (`LOOKUP_LIMIT_PER_MINUTE`, padrão 20). O proxy do GitHub (`github-camo`) é isento, porque todas as imagens de README chegam pelos poucos IPs dele.
- Requisições simultâneas para o mesmo usuário fazem uma única consulta ao GitHub.

## Desenvolvimento

```bash
# API
cd backend
uv venv -p 3.12 .venv && uv pip install -p .venv/bin/python -r requirements-dev.txt
.venv/bin/python -m pytest -q
.venv/bin/uvicorn app.main:app --reload          # http://localhost:8000/api/docs
.venv/bin/python -m app.cli --sample --theme neon_sunset --out /tmp/card.svg

# Estúdio (em outro terminal; o Vite repassa /api para a porta 8000)
cd frontend
npm install
npm run dev          # http://localhost:5173
npm run build        # gera frontend/dist
```

Variáveis opcionais do estúdio (no build): `VITE_PUBLIC_API_URL` (domínio usado nos códigos copiados; padrão: o próprio domínio da página) e `VITE_ACTION_REPO` (repositório da GitHub Action; padrão `brunokobi/git-readme-studio`).

Estrutura:

```text
Dockerfile             # imagem única: build do estúdio + API
action.yml             # GitHub Action (modo sem servidor)
examples/              # workflow pronto para copiar
frontend/src/
├── App.tsx            # estúdio: usuário, temas, opções, preview, exportação
├── components/        # ThemeSelector, LivePreview, CodeExporter, VisitorRadar
└── lib/studio.ts      # URLs e geração dos códigos (Markdown, HTML, YAML)
backend/app/
├── main.py            # endpoints, cache headers, limite por IP, serve o estúdio em /
├── cli.py             # gera um card pela linha de comando (usado pela GitHub Action)
├── config.py          # variáveis de ambiente
├── models.py          # UserStats, LanguageStat, RepoHighlight
├── github_service.py  # GraphQL v4 + fallback REST v3, cache, rodízio de tokens
├── geo_service.py     # localização aproximada do visitante (sem guardar IP)
├── sample.py          # perfil de exemplo
└── themes/            # um módulo por tema + base.py com helpers SVG
```

Regras dos temas: todo texto dinâmico passa por `esc()`; nada de `<script>`, `<foreignObject>` ou fontes externas; o avatar vai embutido em base64; as animações respeitam `prefers-reduced-motion` (nada fica invisível se a animação for desligada). Os testes em `backend/tests` conferem isso para todos os temas.
