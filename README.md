<div align="center">

# Git README Studio BK

**Cards SVG com temas para o README do seu perfil do GitHub. Grátis, sem login, sem token.**

**[🎨 Abrir o estúdio](https://readme.brunokobi.tech)** · **[📦 Repositório](https://github.com/brunokobi/git-readme-studio)** · **[📰 Notícias de IA](https://brunokobi.tech/news)** · **[♥ Apoiar](https://github.com/sponsors/brunokobi)**

[![Sponsor](https://img.shields.io/badge/Sponsor-%E2%9D%A4-EA4AAA?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/brunokobi)
[![Temas](https://img.shields.io/badge/temas-10-FF69B4)](#galeria-de-temas)
[![GitHub Action](https://img.shields.io/badge/GitHub%20Action-pronta-2088FF?logo=githubactions&logoColor=white)](#opção-c-github-actions-sem-depender-do-servidor)
[![Docker](https://img.shields.io/badge/Docker-1%20container-2496ED?logo=docker&logoColor=white)](#hospedar-o-seu-próprio-servidor)
<br/>
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](backend)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)](backend)
[![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)](frontend)
[![TypeScript](https://img.shields.io/badge/TypeScript-strict-3178C6?logo=typescript&logoColor=white)](frontend)
[![Vite](https://img.shields.io/badge/Vite-8-646CFF?logo=vite&logoColor=white)](frontend)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind-4-06B6D4?logo=tailwindcss&logoColor=white)](frontend)
<br/>
[![Stars](https://img.shields.io/github/stars/brunokobi/git-readme-studio?style=social)](https://github.com/brunokobi/git-readme-studio/stargazers)
[![Último commit](https://img.shields.io/github/last-commit/brunokobi/git-readme-studio)](https://github.com/brunokobi/git-readme-studio/commits/main)

<img src="docs/themes/neon_sunset.png" alt="Perfil completo no tema Neon Sunset: card principal, minijogo, conquistas, stack e notícias numa imagem só" width="720" />

</div>

---

## Sobre o projeto

O **Git README Studio BK** transforma o seu perfil do GitHub em cards animados para o README, com a cara de um jogo ou de uma ferramenta corporativa. Você digita o usuário no estúdio, escolhe o tema, ajusta o que quiser e copia uma linha de Markdown: o card passa a se atualizar sozinho.

- **12 temas**: Matrix BK, Neon Sunset, Fantasy RPG, Arcade, Tactical Ops, War Cards, Anime Hero, Football Card, Candy Pink, Fluent, Material e Minimal. Vão do terminal Matrix e do fliperama 8-bit à carta de jogador de futebol, janela de RPG clássico, carta holográfica, janela de status de caçador de anime, um painel fofo em rosa pastel, um currículo de uma página para recrutadores e painéis no estilo Microsoft 365 e Google. Todos têm layout completo (top 10 repositórios) e compacto, e **versão clara e escura** (`mode=light` ou `mode=dark`).
- **Tudo animado ao carregar**: os números sobem contando do zero até o valor real, e as barras e os gráficos crescem. Quem tem a opção de reduzir animações no sistema vê o card já pronto, sem movimento.
- **Minijogo de contribuições** por tema: cobrinha, corrida noturna, caça ao tesouro, defesa espacial, jogo da memória, drible, campo minado e quebra-blocos, montados sobre o seu calendário.
- **Contatos e redes** como badges clicáveis no estilo do tema (LinkedIn, Instagram, X, YouTube, portfólio, WhatsApp, telefone, e-mail, Telegram).
- **Notícias de IA ao vivo**: as manchetes mais importantes do momento, vindas de [brunokobi.tech/news](https://brunokobi.tech/news), no estilo do tema.
- **6 idiomas**: português (padrão), inglês, hindi, mandarim, japonês e alemão. O seletor 🌐 do estúdio traduz a interface **e os textos de todas as imagens** (cards, minijogos, badges, notícias e erros); nas URLs é o parâmetro `lang=en|hi|zh|ja|de`.
- **Público e sem cadastro**: ninguém precisa de token nem de login. Quem preferir não depender do servidor usa a GitHub Action, que gera os SVGs dentro do próprio repositório.

Feito com FastAPI (Python) no servidor e React + Vite + Tailwind no estúdio, num único container Docker. O estúdio usa a mesma identidade visual do [portfólio brunokobi.tech](https://brunokobi.tech): fundo preto, verde `#42c920` com brilho, Poppins e o 🛸. Os SVGs não têm script nem fonte externa, então passam pelo proxy de imagens do GitHub.

---

## Sumário

- [Sobre o projeto](#sobre-o-projeto)
- [Galeria de temas](#galeria-de-temas)
- [Como colocar no seu perfil](#como-colocar-no-seu-perfil)
  - [Opção A: pelo estúdio (mais fácil)](#opção-a-pelo-estúdio-mais-fácil)
  - [Opção B: montando o link na mão](#opção-b-montando-o-link-na-mão)
  - [Opção C: GitHub Actions (sem depender do servidor)](#opção-c-github-actions-sem-depender-do-servidor)
- [Hospedar o seu próprio servidor](#hospedar-o-seu-próprio-servidor)
- [Referência da API](#referência-da-api)
- [Como funciona](#como-funciona)
- [Desenvolvimento](#desenvolvimento)
- [Apoie o projeto](#apoie-o-projeto)

---

## Galeria de temas

Prints gerados com um perfil de exemplo, do jeito que a imagem chega ao README: **tudo numa imagem só**, dentro da moldura do tema (card principal no layout **completo**, com top 10 repositórios e estatísticas extras; minijogo e conquistas lado a lado; stack; top 3 notícias de IA). Quem quiser um card menor usa `layout=compact`. Os prints são estáticos: no README, as animações (chuva de código, sirene, raios, fumaça, pétalas, carta virando...) rodam de verdade. Em negrito, o nome do tema; em código, o valor do parâmetro `theme=`.

| **Matrix BK** · `matrix_8bit` | **Neon Sunset** · `neon_sunset` |
|:---:|:---:|
| <img src="docs/themes/matrix_8bit.png" alt="matrix_8bit" width="400" /> | <img src="docs/themes/neon_sunset.png" alt="neon_sunset" width="400" /> |
| Terminal CRT no espaço: céu estrelado atrás da chuva de código verde (que cai também no minijogo, nas conquistas, na stack e nas notícias), foto colorida, disco voador em pixel art com o selo no feixe, telemetria de boot, top 10 em `ls -lS`, mapa de atividade e cron por dia da semana | HUD neon: céu violeta em cima e, da metade para baixo, uma avenida à beira-mar no pôr do sol com palmeiras e uma viatura de patrulha: procurado, saldo, arsenal, top 10 de missões "most wanted" e ficha criminal |

| **Fantasy RPG** · `rpg` | **Arcade** · `arcade` |
|:---:|:---:|
| <img src="docs/themes/rpg.png" alt="rpg" width="400" /> | <img src="docs/themes/arcade.png" alt="arcade" width="400" /> |
| Janela de RPG clássico: avatar em pixel art, HP/MP, atributos, grimório, crônica e inventário de itens lendários (top 10) | Fliperama 8-bit: high score top 10, nota S, A ou B, 8 conquistas e fase com canos e moedas |

| **Tactical Ops** · `scifi_hud` | **War Cards** · `tcg_card` |
|:---:|:---:|
| <img src="docs/themes/scifi_hud.png" alt="scifi_hud" width="400" /> | <img src="docs/themes/tcg_card.png" alt="tcg_card" width="400" /> |
| Console de operações táticas: patente do agente (Águia, Supremo ou Global) com emblema, placa de metal rebitada, mostradores analógicos em âmbar, telemetria numa folha presa por clipe, alvos com faders (top 10) e tubos nixie | Carta holográfica: moldura em arco-íris com brilho e faíscas, habilidades, atributos coloridos e deck list com raridade (top 10) |

| **Football Card** · `football_manager` | **Arcade** · `arcade · layout=compact` |
|:---:|:---:|
| <img src="docs/themes/football_manager.png" alt="football_manager" width="400" /> | <img src="docs/themes/arcade_compact.png" alt="arcade · layout=compact" width="400" /> |
| Carta de jogador em três modelos com moldura dourada (preta, azul ou branca, pelo geral), que chega virada para baixo e vira ao carregar, moldura quadriculada, estilos de entrosamento em ícones, calendário e elenco top 10 | Exemplo do layout compacto, para quem prefere um card menor |

| **Anime Hero** · `anime` | **Anime Hero** · `anime · layout=compact` |
|:---:|:---:|
| <img src="docs/themes/anime.png" alt="anime" width="400" /> | <img src="docs/themes/anime_compact.png" alt="anime · layout=compact" width="400" /> |
| Janela de status de caçador: barras neon violeta em cima e embaixo com um brilho correndo, foto oval com fumaça preta animada subindo por trás e sombras saindo da moldura, selo de rank (S, A ou B), nível, HP/MP, fadiga, atributos com ícones, habilidades com nível, missão diária e portais top 10 com rank. Sem avatar, aparece um herói encapuzado original de olhos brilhantes | O mesmo caçador no layout compacto: jogador e status lado a lado |

| **Candy Pink** · `kawaii_pink` · `mode=light` | **Candy Pink** · `kawaii_pink` · `mode=dark` |
|:---:|:---:|
| <img src="docs/themes/kawaii_pink_light.png" alt="kawaii_pink · mode=light" width="400" /> | <img src="docs/themes/kawaii_pink_dark.png" alt="kawaii_pink · mode=dark" width="400" /> |
| Painel fofo em rosa pastel: moldura de pérolas, nome em letra cursiva com brilho, KPIs com adesivos, top 10 com barras de bala, cupcakes nas linguagens, heatmap de corações e dias da semana em sorvetes | Versão "rosé night": fundo ameixa com os mesmos enfeites em rosa e dourado. No estúdio, o tema abre no modo claro |

| **Fluent** · `fluent · mode=light` | **Fluent** · `fluent · mode=dark` |
|:---:|:---:|
| <img src="docs/themes/fluent_light.png" alt="fluent · mode=light" width="400" /> | <img src="docs/themes/fluent_dark.png" alt="fluent · mode=dark" width="400" /> |
| Estilo de app web corporativo (Microsoft 365): barra de suíte azul, ribbon, KPIs e data grid top 10 |  |

| **Material** · `material · mode=light` | **Material** · `material · mode=dark` |
|:---:|:---:|
| <img src="docs/themes/material_light.png" alt="material · mode=light" width="400" /> | <img src="docs/themes/material_dark.png" alt="material · mode=dark" width="400" /> |
| Estilo de app web do Google (Material 3): barra de pesquisa, scorecards nas 4 cores e tabela top 10 |  |

| **Minimal** · `minimal · mode=light` | **Minimal** · `minimal · mode=dark` |
|:---:|:---:|
| <img src="docs/themes/minimal_light.png" alt="minimal · mode=light" width="400" /> | <img src="docs/themes/minimal_dark.png" alt="minimal · mode=dark" width="400" /> |
| Currículo de uma página, pensado para recrutadores: nome, área e contato no topo; resumo profissional e projetos em destaque (com descrição e data de atualização) na coluna principal; competências com bolinhas de nível, indicadores e atividade na lateral. Sem metáforas de jogo. No estúdio, abre no modo claro |  |

### Modo claro em todos os temas

Todo tema tem versão clara e escura. Candy Pink, Fluent, Material e Minimal foram desenhados nos dois modos; nos outros oito, a versão clara é gerada a partir da escura (o fundo fica claro, o texto escuro e as cores de destaque mais fortes para continuar legíveis), com ajustes feitos à mão onde precisou. Basta `mode=light` na URL ou o botão **Claro** no estúdio.

No print abaixo, só o card principal dentro da moldura de cada tema (`game=0&ach=0`).

<img src="docs/themes/light_mode.png" alt="Modo claro dos temas Matrix BK, Neon Sunset, Fantasy RPG, Arcade, Tactical Ops, War Cards, Anime Hero e Football Card" width="820" />

### Níveis que mudam o visual

Em sete temas a aparência muda de acordo com o perfil: os números são recalculados a cada geração do card, então o nível sobe sozinho conforme o perfil cresce. As contas usam escala logarítmica (os primeiros números contam muito, depois cresce devagar). No estúdio, o painel **Como o nível muda neste tema** aparece embaixo do preview.

| Tema | O que muda | Como é calculado | Níveis |
|---|---|---|---|
| `anime` | Letra e cor do selo de **rank de caçador** | Média de commits (máx. em 2.000), contribuições no ano (1.000), estrelas (500), seguidores (200), PRs (200) e anos de conta (10) | **S** ≥ 70% · **A** 58–69% · **B** abaixo de 58%. Os portais (repositórios) também têm rank pelas estrelas: **S** ≥ 100 · **A** 25–99 · **B** abaixo |
| `football_manager` | Cor e acabamento da **carta** | Geral 40–99: média ponderada de ritmo (contribuições), finalização (commits), passe (PRs), drible (linguagens e volume de código), defesa (issues) e físico (tempo de conta e maior sequência) | **Lenda** (branca e dourada) ≥ 85 · **Seleção do ano** (azul e dourada) 75–84 · **Destaque** (preta e dourada) < 75 |
| `scifi_hud` | **Patente** do agente, com emblema no cabeçalho | Pontuação ponderada de commits, contribuições no ano, PRs e estrelas | **Global** ≥ 85% · **Supremo** 70–84% · **Águia** abaixo de 70% |
| `tcg_card` | **Raridade** e força do brilho holográfico | Poder = estrelas + 2 × seguidores + commits ÷ 20. No deck, cada repositório tem a raridade das próprias estrelas (épica a partir de 25, lendária a partir de 100). Todas as cartas têm moldura holográfica e um brilho que atravessa a carta | **Lendária** ≥ 2000 · **Épica** 500–1999 · **Rara** abaixo de 500 |
| `arcade` | Letra e cor da **nota** | Pontuação ponderada de commits, estrelas, PRs, seguidores, contribuições no ano e maior sequência | **S** ≥ 85% · **A** 70–84% · **B** abaixo de 70% |
| `neon_sunset` | Estrelas acesas no **nível de procurado** | Contribuições no último ano | ★5 ≥ 2000 · ★4 de 1000 a 1999 · ★3 abaixo de 1000 |
| `rpg` | **Nível do herói** e cor dos itens do inventário | Nível 1–99 pelo XP = commits + 3 × PRs + 2 × issues + 5 × estrelas; cada item (repositório) pela quantidade de estrelas | **Lendário** ≥ 100 · **Épico** 25–99 · **Raro** abaixo de 25 |

Os outros temas (`matrix_8bit`, `kawaii_pink`, `minimal`, `fluent`, `material`) mostram os números sem faixas de nível.

### Idiomas

Todo texto desenhado nas imagens segue o parâmetro `lang` (padrão `pt`): títulos, rótulos, datas, dias da semana, conquistas, posições, raridades, mensagens de erro. Os termos de jogo usam o que cada idioma costuma usar (`FIM DE JOGO`, `SPIEL VORBEI`, `ゲームオーバー`...). Os seus dados (nome, repositórios, linguagens) e as manchetes das notícias ficam como estão.

<img src="docs/themes/languages.png" alt="O mesmo card em português, inglês, hindi, mandarim, japonês e alemão" width="820" />

### Minijogos de contribuições (extra)

Um SVG separado, para usar junto com o card: um joguinho animado em cima do seu calendário de contribuições, com o visual do tema. Cada tema tem o seu jogo:

| Tema | Jogo |
|---|---|
| `matrix_8bit`, `arcade` | **Cobrinha** (Snake): a cobrinha come cada dia com contribuição |
| `neon_sunset` | **Corrida Noturna** (Night Drive): um carro neon percorre as faixas recolhendo os dias |
| `rpg` | **Caça ao Tesouro** (Treasure Hunt): um herói explora a masmorra coletando moedas e gemas |
| `scifi_hud` | **Protocolo de Desarme** (Defuse Protocol): uma carga de explosivo plástico sendo desarmada: a grade de contribuições é a tela da carga, presa em blocos com fita, e embaixo fica o detonador ligado por fios, com teclado digitando o código, cronômetro vermelho em contagem regressiva, LED piscando e barra de desarme. Um scanner varre as colunas e desarma cada dia ativo; no fim, o relógio para em 00:00 verde |
| `tcg_card` | **Duelo da Memória** (Memory Duel): cartas viradas para baixo revelam o ano em onda |
| `anime` | **Invasão de Portal** (Gate Raid): numa janela do sistema, os portais do calendário se dissolvem em fumaça preta e roxa, coluna por coluna, revelando os dias de contribuição por baixo |
| `football_manager` | **Desafio de Drible** (Dribble Challenge): a bola dribla por todos os dias ativos num campo riscado a giz até o GOL! |
| `kawaii_pink` | **Caça aos Laços** (Bow Hunt): uma varinha abre o papel de presente e revela laços, corações e estrelas; embaixo, sorvetes por dia da semana |
| `fluent` | **Campo Minado** (Minesweeper): um clique abre o tabuleiro em cascata |
| `material` | **Quebra-Blocos** (Breakout): raquete e bolinha quebram o calendário coluna por coluna |
| `minimal` | **Linha do Tempo** (Timeline): o calendário aparece coluna a coluna atrás de uma linha de progresso |

O nome e os textos do jogo seguem o `lang` (ex.: `Campo Minado`, `扫雷`, `Schatzsuche`). No servidor público são os **últimos ~90 dias**; quem hospeda o próprio servidor com `GITHUB_TOKEN` (ou usa a GitHub Action) tem o **ano inteiro**.

<img src="docs/themes/games.png" alt="Minijogos de cada tema" width="820" />

### Contatos e redes (opcional)

LinkedIn, Instagram, X, YouTube, portfólio, WhatsApp, telefone, e-mail e Telegram viram **badges clicáveis no estilo do tema**, um por contato (dentro do README cada imagem só aceita um link, então cada contato é uma imagem). Nada aparece por padrão: no estúdio, preencha só o que quiser em **Contatos e redes**.

```markdown
[![LinkedIn](https://readme.brunokobi.tech/api/badge?kind=linkedin&value=/in/SEU_USUARIO&theme=arcade)](https://www.linkedin.com/in/SEU_USUARIO)
[![WhatsApp](https://readme.brunokobi.tech/api/badge?kind=whatsapp&value=%2B55%2027%2099999-0000&theme=arcade)](https://wa.me/5527999990000)
```

`kind`: `linkedin`, `instagram`, `x`, `youtube`, `portfolio`, `whatsapp`, `phone`, `email`, `telegram`. `value` é o texto exibido no badge. O GitHub não deixa link `tel:` clicável; para telefone, prefira o WhatsApp.

<img src="docs/themes/contacts.png" alt="Badges de contato em cada tema" width="820" />

### Notícias de IA (opcional)

Um card com as **notícias de IA mais importantes do momento**, desenhado no estilo do tema: log de terminal no `matrix_8bit`, placar de high score no `arcade`, pregão da guilda no `rpg`, alertas do mercado da bola no `football_manager`, monitor CRT com carimbos no `scifi_hud`, notificações do sistema numa janela de status no `anime`, caixa de entrada no `fluent`, pergaminho com corações e laços no `kawaii_pink`, lista limpa no `minimal`... Não depende do seu usuário do GitHub. No estúdio, a opção **Incluir notícias de IA** já vem marcada: escolha top 3, 5 ou 10, ou desmarque se não quiser.

```markdown
[![Top notícias de IA](https://readme.brunokobi.tech/api/news?theme=arcade&limit=5)](https://brunokobi.tech/news)
```

As manchetes vêm do painel [brunokobi.tech/news](https://brunokobi.tech/news), que lê 54 feeds (laboratórios de IA, imprensa de tecnologia, pesquisa e Brasil), tira spam e notícia velha e dá uma nota a cada uma. A lista atualiza a cada 30 minutos, no idioma original de cada fonte. A imagem inteira leva para o painel; as notícias em si não são clicáveis, porque dentro do README cada imagem aceita um link só.

<img src="docs/themes/news.png" alt="Card de notícias de IA em cada tema" width="820" />

### Stack (opcional)

Um card com as **tecnologias que você usa**, agrupadas (linguagens, frontend, backend, bancos de dados, nuvem, dados e IA, ferramentas), no estilo do tema. No estúdio, abra **Stack** e clique nas tecnologias (até 30); a ordem dos cliques é a ordem no card. Cada tecnologia aparece com o nome e uma sigla na cor dela, sem logotipos. Não depende do seu usuário do GitHub.

```markdown
![Minha stack](https://readme.brunokobi.tech/api/stack?items=python,typescript,react,fastapi,postgresql,docker&theme=anime)
```

A lista completa de ids fica em [`/api/stack/catalog`](https://readme.brunokobi.tech/api/stack/catalog).

<img src="docs/themes/stack.png" alt="Card de stack no tema Anime Hero" width="720" />

### Conquistas

Oito medalhas calculadas a partir dos seus números públicos no GitHub, cada uma com três níveis (bronze, prata e ouro). O formato da medalha muda com o tema: escudo no Fantasy RPG, hexágono no Tactical Ops e no Anime Hero, insígnias colecionáveis num estojo no War Cards (cada uma com formato e metal próprios, moldura holográfica), quadrado no Matrix BK e no Arcade, troféu no Football Card. No estúdio, **Incluir conquistas** já vem marcado.

| Medalha | O que conta | Bronze | Prata | Ouro |
|---|---|---|---|---|
| Em chamas | melhor sequência de dias com contribuição | 7 | 30 | 100 |
| Estrelado | estrelas recebidas | 10 | 100 | 1.000 |
| Mão na massa | commits | 100 | 1.000 | 5.000 |
| Colaborador | pull requests | 10 | 100 | 500 |
| Poliglota | linguagens no top 5 | 2 | 3 | 5 |
| Veterano | anos no GitHub | 1 | 5 | 10 |
| Influente | seguidores | 10 | 100 | 1.000 |
| Constante | dias com contribuição nos últimos 12 meses | 50 | 150 | 300 |

```markdown
![Conquistas](https://readme.brunokobi.tech/api/achievements?user=SEU_USUARIO&theme=rpg)
```

<img src="docs/themes/achievements.png" alt="Card de conquistas no tema Fantasy RPG" width="720" />

### Tudo numa imagem só

No código gerado pelo estúdio, **todos os cards viram uma imagem só**: o card principal, o minijogo e as conquistas lado a lado (cada um com metade da largura e a mesma altura), a stack e as notícias, empilhados num único SVG de 800 px, sem títulos nem divisórias entre eles. Só os badges de contato e o selo “feito com” ficam à parte, logo abaixo, porque cada um leva o seu próprio link.

```markdown
[![Meu perfil](https://readme.brunokobi.tech/api/profile?user=SEU_USUARIO&theme=neon_sunset&stack=python,react,docker&news=3)](https://github.com/SEU_USUARIO)
```

Parâmetros além dos do card: `game=0` tira o minijogo, `ach=0` tira as conquistas, `stack=` recebe os ids da stack e `news=` o número de notícias (0 a 10, padrão 0). Se o feed de notícias cair, a imagem sai sem elas em vez de quebrar. Cada card continua animado dentro da imagem. Em todos os temas, a imagem é sempre **um card só**, seja qual for a combinação escolhida (com ou sem minijogo, conquistas, stack ou notícias): uma única moldura no estilo do tema envolve tudo, cada parte perde a borda própria e aparece como uma seção dentro dela, e a assinatura vai uma vez só, na moldura. No War Cards, a moldura é a holográfica, no metal da raridade. No Football Card, a moldura é um gramado com as linhas brancas do campo: laterais, escanteios, grandes áreas, meio-campo e círculo central. No Matrix BK, a chuva de código cai também nas margens. No Neon Sunset, uma sirene de polícia: a cada poucos segundos uma luz vermelha e depois uma azul atravessam o card da esquerda para a direita, bem suaves para não atrapalhar a leitura, enquanto a borda pisca em vermelho e azul. No Fantasy RPG, a moldura é dourada como os cantos de filigrana da janela, partículas de mana douradas e azuis sobem pelas margens e entre as seções, e raios dourados estalam sobre a borda, cada um no seu tempo, piscando como relâmpagos. No Anime Hero, a moldura do card principal envolve tudo: barras de neon roxo com brilho passando em cima e embaixo, pilares azuis nas laterais e no fundo a mesma fumaça da foto: uma luz roxa por trás e fumaça preta subindo, crescendo e se desfazendo, como sombras. No Tactical Ops, tudo fica numa única chapa de metal escovado parafusada em volta, e uma mira trava no card: os colchetes dos quatro cantos se fecham, piscam ao travar e abrem de novo, com marcações no meio de cada lado. No Arcade, a tela vira uma TV antiga: linhas finas de varredura por cima de tudo e uma faixa de luz que desce pela tela sem parar. No Candy Pink, a moldura é uma renda de ondinhas com bolinhas, costura tracejada, laço no topo, corações nos cantos e brilhinhos piscando, e pétalas de cerejeira caem balançando por cima de tudo. Todos os corações batem como um coração de verdade, com duas pulsadas e uma pausa.

Os cards de verdade são SVG animados (estrelas pulsando, radar girando, barras enchendo). As animações param sozinhas para quem ativou "reduzir movimento" no sistema.

---

## Como colocar no seu perfil

O card aparece no **repositório especial do seu perfil**: um repositório público com o **mesmo nome do seu usuário** (ex.: `octocat/octocat`). O `README.md` dele é exibido no topo de `github.com/octocat`.

> Ainda não tem? Em [github.com/new](https://github.com/new), crie um repositório com o nome exatamente igual ao seu usuário, marque **Public** e **Add a README file**.

### Opção A: pelo estúdio (mais fácil)

1. Abra o estúdio: **<https://readme.brunokobi.tech>**.
2. Digite o seu usuário do GitHub e clique em **Carregar perfil**.
3. Escolha o tema na galeria. Se quiser, ajuste o modo claro/escuro, um título ou assinatura (ex.: `BK`), oculte métricas e mantenha **Incluir minijogo**, **Incluir notícias de IA** e **Incluir conquistas** (todos já vêm marcados) e, se quiser, escolha a sua **Stack** e adicione os seus contatos.
4. Na aba **README pronto**, clique em **Copiar**: ela traz o `README.md` inteiro, com tudo numa imagem só e os badges embaixo. Se você já tem um README e só quer encaixar a imagem, use a aba **Markdown**.
5. No GitHub, abra `seu-usuario/seu-usuario` → `README.md` → ícone de lápis (**Edit**), cole o conteúdo (ou só as linhas dos cards, onde quiser) e clique em **Commit changes**.

Pronto: o card aparece no seu perfil e se atualiza sozinho (os dados ficam em cache por algumas horas).

O código copiado termina com um selo **feito com Git README Studio BK**, que leva quem visita o seu perfil até o estúdio, e cada card traz o endereço `readme.brunokobi.tech` em letra pequena no rodapé. O selo vai sempre no código gerado e é uma plaquinha do próprio tema, combinando com a moldura: plaqueta dourada com pedras no Fantasy RPG, placa de metal parafusada com LED no Tactical Ops, gramado com as linhas do campo no Football Card, fita de cetim com laço no Candy Pink, barra de neon roxo fechada no Anime Hero, tarja holográfica no War Cards, plaqueta com linhas de TV antiga no Arcade, linha de terminal com cursor piscando no Matrix BK, placa de neon com a luz da sirene no Neon Sunset e um botão limpo no estilo de cada sistema no Fluent, Material e Minimal. Nos temas feitos para o escuro, a plaquinha mantém as próprias cores no modo claro, para continuar legível.

<img src="docs/themes/made_with.png" alt="Selo feito com Git README Studio BK em cada tema" width="820" />

<img src="docs/studio.png" alt="Estúdio do Git README Studio BK" width="820" />

### Opção B: montando o link na mão

Cole no `README.md` do seu perfil, trocando `SEU_USUARIO`:

```markdown
[![GitHub stats](https://readme.brunokobi.tech/api/card?user=SEU_USUARIO&theme=matrix_8bit)](https://github.com/SEU_USUARIO)
```

Centralizado, com HTML:

```html
<p align="center">
  <a href="https://github.com/SEU_USUARIO">
    <img src="https://readme.brunokobi.tech/api/card?user=SEU_USUARIO&amp;theme=neon_sunset" alt="GitHub stats" width="800" />
  </a>
</p>
```

| Parâmetro | Valores | Padrão |
|---|---|---|
| `user` | seu login do GitHub (**obrigatório**) | |
| `theme` | `matrix_8bit`, `neon_sunset`, `rpg`, `arcade`, `scifi_hud`, `tcg_card`, `anime`, `football_manager`, `kawaii_pink`, `fluent`, `material`, `minimal` | `matrix_8bit` |
| `mode` | `dark` ou `light`, em todos os temas | `dark` (no estúdio, `kawaii_pink`, `fluent`, `material` e `minimal` abrem no claro) |
| `hide` | métricas a ocultar, separadas por vírgula: `commits`, `prs`, `issues`, `stars`, `forks`, `repos`, `followers`, `streak`, `age`, `languages`, `top_repos`, `avatar`, `activity` | |
| `custom_title` | título ou assinatura curta (até 24 caracteres) | depende do tema |
| `layout` | `full` (card completo: top 10 e mais estatísticas) ou `compact` (card menor) | `full` |
| `lang` | idioma dos textos do card: `pt`, `en`, `hi` (hindi), `zh` (mandarim), `ja` (japonês), `de` (alemão) | `pt` |

Exemplos:

```text
/api/card?user=octocat&theme=fluent&mode=light
/api/card?user=octocat&theme=rpg&hide=issues,forks
/api/card?user=octocat&theme=matrix_8bit&custom_title=BK
/api/card?user=octocat&theme=arcade&layout=compact
/api/card?user=octocat&theme=tcg_card&lang=ja
```

**Minijogo:** rota `/api/game` (ou `/api/snake`, mesmo resultado), com `user`, `theme`, `mode`, `lang` e `custom_title`. O jogo muda conforme o tema. Cole embaixo do card:

```markdown
![Minijogo de contribuições](https://readme.brunokobi.tech/api/game?user=SEU_USUARIO&theme=arcade)
```

Os nomes da especificação original continuam aceitos: `gta_vi` → `neon_sunset`, `ms_fluent` → `fluent`, `google_material` → `material`.

### Opção C: GitHub Actions (sem depender do servidor)

O próprio GitHub gera o card uma vez por dia e salva no seu repositório. **Não precisa criar token nem segredo**: o workflow usa o token automático do GitHub. Só a atividade pública é contada.

1. No repositório `seu-usuario/seu-usuario`, clique em **Add file → Create new file**.
2. No nome do arquivo, digite exatamente: `.github/workflows/update-readme-stats.yml`
3. Cole o conteúdo abaixo (troque o `theme` se quiser) e clique em **Commit changes**:

   ```yaml
   name: Update README stats

   on:
     schedule:
       - cron: "0 6 * * *"   # uma vez por dia
     workflow_dispatch:

   permissions:
     contents: write

   jobs:
     stats:
       runs-on: ubuntu-latest
       steps:
         - uses: actions/checkout@v4
         - uses: brunokobi/git-readme-studio@main
           with:
             theme: matrix_8bit        # qualquer tema da galeria
             # mode: light             # fluent / material
             # hide: issues,forks
             # custom_title: "BK"
             # layout: compact         # card menor (o padrão é o completo, com top 10)
             # lang: en                # pt (padrão), en, hi, zh, ja, de
             out: stats.svg
             snake_out: snake.svg      # opcional: gera também o minijogo do tema
         - name: Commit card
           run: |
             git config user.name "github-actions[bot]"
             git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
             git add stats.svg
             [ -f snake.svg ] && git add snake.svg
             git diff --cached --quiet || git commit -m "chore: update stats card"
             git push
   ```

4. Vá na aba **Actions**, escolha **Update README stats** e clique em **Run workflow** para gerar o primeiro card agora.
5. Quando terminar (cerca de 1 minuto), o arquivo `stats.svg` aparece no repositório. Adicione ao `README.md`:

   ```markdown
   ![GitHub stats](./stats.svg)
   ![Minijogo de contribuições](./snake.svg)
   ```

> Se a Action falhar com erro de permissão no `git push`: **Settings → Actions → General → Workflow permissions → Read and write permissions → Save**.

O estúdio também gera esse YAML já preenchido, na aba **GitHub Actions**.

---

## Hospedar o seu próprio servidor

É **um container só** (estúdio + API), e a única configuração é um token do GitHub.

### 1. Criar o token (2 minutos)

1. Acesse [github.com/settings/personal-access-tokens](https://github.com/settings/personal-access-tokens) → **Generate new token** (fine-grained).
2. **Token name**: `git-readme-studio`. **Expiration**: a que preferir.
3. **Repository access**: **Public repositories**.
4. **Não marque nenhuma permissão.** O token só lê dados públicos, então mesmo vazado não altera nada.
5. **Generate token** e guarde o valor.

### 2a. Subir no Coolify

1. **+ New → Public Repository** → `https://github.com/brunokobi/git-readme-studio` (ou o seu fork), branch `main`.
2. **Build Pack**: `Dockerfile` (o da raiz do repositório).
3. **Ports Exposes**: `8000`.
4. **Domains**: o seu domínio, ex.: `https://readme.seudominio.com`.
5. **Environment Variables**:

   | Variável | Valor |
   |---|---|
   | `GITHUB_TOKEN` | o token do passo 1 |
   | `BEHIND_CLOUDFLARE` | `true` se o domínio passa pelo proxy do Cloudflare (nuvem laranja); senão, não precisa |

6. **Deploy**. Quando terminar, `https://seu-dominio/api/health` responde `{"status":"ok", ...}`.

### 2b. Ou com Docker Compose

```bash
git clone https://github.com/brunokobi/git-readme-studio.git
cd git-readme-studio
cp .env.example .env          # coloque o token em GITHUB_TOKEN=
docker compose up -d --build  # estúdio em http://localhost:8000
```

### Variáveis de ambiente

| Variável | Padrão | Para que serve |
|---|---|---|
| `GITHUB_TOKEN` | | Token usado para ler os dados públicos. |
| `GITHUB_TOKENS` | | Vários tokens separados por vírgula. As consultas revezam entre eles e pulam o que estiver no limite. |
| `BEHIND_CLOUDFLARE` | `false` | Lê o IP real do visitante no cabeçalho do Cloudflare. |
| `CACHE_TTL_SECONDS` | `10800` | Quanto tempo os dados de um usuário ficam em cache (3 h). |
| `LOOKUP_LIMIT_PER_MINUTE` | `20` | Consultas **novas** ao GitHub por IP e por minuto. O proxy de imagens do GitHub é isento. |
| `VISITOR_LIMIT_PER_MINUTE` | `30` | Limite do radar de visitante por IP. |
| `NEWS_API_URL` | `https://brunokobi.tech/.netlify/functions/news-top` | De onde vêm as notícias de IA (JSON `{generatedAt, items}`). |
| `NEWS_CACHE_SECONDS` | `1800` | Quanto tempo a lista de notícias fica em cache (30 min). |
| `NEWS_TIMEOUT` | `5` | Segundos de espera pela lista de notícias (só a primeira busca é esperada; as renovações correm em segundo plano). |
| `DEFAULT_THEME` | `matrix_8bit` | Tema usado quando `theme` não é informado ou não existe. |
| `CORS_ORIGINS` | `*` | Origens que podem chamar a API pelo navegador. |

Sem token o serviço também sobe, mas usa a API REST sem autenticação: são 60 consultas por hora por IP do servidor, e os números ficam aproximados.

---

## Referência da API

| Rota | O que faz |
|---|---|
| `GET /` | Estúdio web. |
| `GET /api/card` | Card do usuário. Erros (usuário inexistente, limite do GitHub) viram um SVG de erro no próprio tema, nunca imagem quebrada. |
| `GET /api/game` · `/api/snake` | Minijogo do tema sobre o calendário de contribuições. |
| `GET /api/demo?theme=` | Card com um perfil de exemplo, sem chamar o GitHub. |
| `GET /api/demo/game?theme=` | Minijogo com o perfil de exemplo. |
| `GET /api/badge?kind=&value=&theme=` | Badge de contato (LinkedIn, WhatsApp, e-mail...) no estilo do tema. |
| `GET /api/stack?items=&theme=` | Card de stack com as tecnologias escolhidas (ids separados por vírgula, até 30). |
| `GET /api/stack/catalog` | Lista de tecnologias e categorias que o card de stack conhece. |
| `GET /api/achievements?user=&theme=` | Card de conquistas: oito medalhas de bronze, prata e ouro. |
| `GET /api/demo/achievements?theme=` | Card de conquistas com o perfil de exemplo. |
| `GET /api/profile?user=&theme=&game=&ach=&stack=&news=` | O perfil inteiro numa imagem só: card, minijogo e conquistas lado a lado, stack e notícias. |
| `GET /api/demo/profile?theme=` | A mesma imagem com o perfil e as notícias de exemplo, sem rede. |
| `GET /api/made-with?theme=` | Selo "feito com Git README Studio BK" como uma plaquinha do tema (40 px de altura). |
| `GET /api/news?theme=&mode=&limit=` | Top notícias de IA (1 a 10, padrão 5) no estilo do tema. Se o feed cair, mostra a última lista boa ou um aviso no tema. |
| `GET /api/demo/news?theme=` | Card de notícias com manchetes de exemplo, sem rede. |
| `GET /api/visitor.svg?theme=` | Badge com a cidade aproximada de quem abre a página. |
| `GET /api/themes` | Lista de temas, modos e métricas ocultáveis. |
| `GET /api/health` | Status e quantidade de tokens configurados. |
| `GET /api/docs` | Documentação interativa (OpenAPI). |

---

## Como funciona

- **Dados:** API GraphQL v4 do GitHub (commits de todos os anos, streak, linguagens por bytes, top repositórios), com fallback para a REST v3. O avatar vai embutido no SVG em base64.
- **Cache:** 3 h por usuário no servidor, mais `Cache-Control` de 2 h no card, que o proxy de imagens do GitHub (camo) respeita. Requisições simultâneas para o mesmo usuário fazem uma consulta só.
- **SVG seguro para o GitHub:** sem `<script>`, `<foreignObject>` ou fontes externas. Todo texto dinâmico passa por escape de XML. Os testes conferem isso em todos os temas.
- **Notícias de IA:** o servidor busca uma vez a cada 30 min a lista já pontuada pela function `news-top` do portfólio, valida item a item (só links http/https) e guarda a última lista boa para quando o feed falhar. A lista é buscada já ao subir o servidor; quando vence, a imagem sai na hora com a cópia guardada enquanto uma única busca a renova em segundo plano, então nenhuma imagem fica esperando o feed.
- **Radar de visitante:** funciona em páginas web, **não dentro de um README**. O GitHub busca as imagens pelo proxy dele, então o servidor veria o IP do GitHub, nunca o de quem visita o perfil. O IP é consultado num serviço de geolocalização e não é guardado.

---

## Desenvolvimento

```bash
# API (Python 3.12)
cd backend
uv venv -p 3.12 .venv && uv pip install -p .venv/bin/python -r requirements-dev.txt
.venv/bin/python -m pytest -q
.venv/bin/uvicorn app.main:app --reload          # http://localhost:8000/api/docs
.venv/bin/python -m app.cli --sample --theme rpg --out /tmp/card.svg

# Estúdio (em outro terminal; o Vite repassa /api para a porta 8000)
cd frontend
npm install
npm run dev          # http://localhost:5173
npm run build        # gera frontend/dist
```

Variáveis opcionais do estúdio, usadas no build: `VITE_PUBLIC_API_URL` (domínio usado nos códigos copiados; padrão: o próprio domínio da página) e `VITE_ACTION_REPO` (repositório da GitHub Action; padrão `brunokobi/git-readme-studio`).

```text
Dockerfile             # imagem única: build do estúdio + API
action.yml             # GitHub Action (modo sem servidor)
examples/              # workflow pronto para copiar
docs/                  # prints dos temas e do estúdio
frontend/src/
├── App.tsx            # estúdio: usuário, temas, opções, preview, exportação
├── i18n.tsx           # textos do estúdio em pt-BR, en, hi, zh, ja, de + seletor de idioma
├── components/        # ThemeSelector, LivePreview, CodeExporter, VisitorRadar
└── lib/studio.ts      # URLs e geração dos códigos (Markdown, HTML, YAML)
backend/app/
├── main.py            # endpoints, cache headers, limite por IP, serve o estúdio em /
├── cli.py             # gera um card pela linha de comando (usado pela GitHub Action)
├── config.py          # variáveis de ambiente
├── models.py          # UserStats, LanguageStat, RepoHighlight
├── github_service.py  # GraphQL v4 + fallback REST v3, cache, rodízio de tokens
├── geo_service.py     # localização aproximada do visitante (sem guardar IP)
├── news_service.py    # notícias de IA do portfólio: validação, cache e última lista boa
├── sample.py          # perfil de exemplo
└── themes/            # um módulo por tema + base.py; games.py/snake.py (minijogos), contacts.py (badges), news.py (notícias)
```

Para criar um tema novo: crie `backend/app/themes/<id>.py` com uma classe que herda `Theme` e implementa `render`, `render_error` e `render_visitor`, e registre a classe em `themes/__init__.py`. Os testes passam a cobrir o tema novo automaticamente.

---

## Apoie o projeto

Se o Git README Studio BK deixou o seu perfil mais bonito, considere apoiar:

**Pix (celular): `(27) 99945-2979`**, de qualquer valor.

[![Sponsor no GitHub](https://img.shields.io/badge/Sponsor%20no%20GitHub-%E2%9D%A4-EA4AAA?style=for-the-badge&logo=githubsponsors&logoColor=white)](https://github.com/sponsors/brunokobi) [![SPONSORS.md](https://img.shields.io/badge/n%C3%ADveis%20de%20apoio-SPONSORS.md-24292e?style=for-the-badge&logo=markdown&logoColor=white)](SPONSORS.md)

Doação é apoio voluntário: o estúdio continua gratuito para todos.

Também ajuda deixar uma ⭐ no repositório.

---

<p align="center">
  <a href="https://github.com/sponsors/brunokobi">♥ GitHub Sponsors</a> ·
  <a href="SPONSORS.md">Níveis de apoio</a> ·
  <a href="https://github.com/brunokobi/git-readme-studio">Repositório</a> ·
  <a href="https://readme.brunokobi.tech">Estúdio</a>
  <br />
  © 2026 Bruno Kobi. Todos os direitos reservados.
</p>
