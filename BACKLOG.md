# Tibia Panda — Produto · Status & Backlog

_Atualizado: 2026-12-07_

Objetivo: ser o hub do Tibia BR — ferramentas de alto padrão **e** comunidade. Regra permanente: **dados reais, nunca inventados**. O produto cresceu além das builds: hoje tem bosses, eventos/agenda, hunt analyser, economia (Panda Coins)/store e conta social. Esta primeira parte é o **roadmap atual por área**; a parte detalhada de **Builds & Ferramentas** segue preservada mais abaixo.

---

## 🔎 Party finder: busca de personagem com a TibiaData fora + share certo (builds 2026-12-08pfbusca75 e pfshare76)
- pfshare76: o Party finder calculava o share como 2/3 pra baixo até 4/3 pra cima (371 dava 247 a 495). Agora usa a regra do Tibia, igual à calculadora de Exp share: mínimo = 2/3 arredondado pra cima, máximo = 3/2 arredondado pra baixo (371 dá 248 a 556). Mesmo ajuste na calculadora antiga calcPT e nos stats da página de char (cpgStats), que usavam Math.round.
- 08/12: "Corda do Birinbau" dava "A API do Tibia (TibiaData) não respondeu". Não era bug de nome com espaço: a rota /v4/character da TibiaData estava dando 502 para qualquer char (oficial e Worker), enquanto /world e /guild funcionavam. O espelho tibiadata.bytewizards.de responde 404 para tudo (morto).
- Correção: se /v4/character falhar, pfSearchChar procura o nome na lista de online do mundo (cache do último carregamento) e nos membros da guild Pandas. Achando, preenche a faixa de share e marca "(lista de online)". Sem achar, explica que a busca está fora e que dá para ajustar a faixa à mão.
- charlite77: a TibiaData está em "restriction mode" (highscores por vocação devolvem erro 9002; /v4/character dá 502 de forma intermitente). Novo helper tpCharLite/tpCharOrLite (logo depois do tibiaFetch): ficha completa primeiro; se cair, procura nome na lista de online, na guild Pandas e no top 1000 de experiência do mundo (cache 10 min). Usado no Party finder, no Hunt finder (lookupHFChar), na linha de vocação/level do perfil (tpEnrichHero) e no level do formulário de foto de casa. Páginas que precisam de mortes, conquistas, casas ou conta (cpgGo, lookupChar, mortes recentes, vitrine, houses) continuam com a mensagem de erro, para não mostrar dado incompleto como se fosse real.
- apifora78 (08/12 ~20:50 UTC): funções do Supabase publicadas: guild-events v2 (falha da ficha nunca apaga guild; sync e criar evento conferem a guild salva pela lista de membros), jornada-claim v4 (API fora vira "tibia_unavailable", não mais "conquistas privadas"; capítulos só de level usam o level salvo), character-verify v3 (começar cadastro acha o char na lista de online/top 1000 do mundo; verificar continua precisando da ficha porque só ela traz o comentário). Versões antigas e novas em project-files tibiapanda_fallback/. No index.html: mensagens novas para tibia_unavailable (Agenda e Jornada) e o cadastro manda o mundo. Pendente: /api/char e Buscar personagem do site novo (VPS).
- 08/12 testado e descartado: rota /tibiacom/character no Worker lendo o Tibia.com. O parser funciona (testado no próprio Tibia.com), mas o Tibia.com responde 403 para chamadas vindas de Workers da Cloudflare, com qualquer user-agent. Worker voltou ao código original. Código em project-files tibiapanda_fallback/. Depois disso, usar nela o site novo (/api/char e Buscar personagem, no VPS) e a edge function character-verify. Espelho tibiadata.bytewizards.de está morto (404 em tudo).

## 🧮 Fórmula de dano revisada + builds 200/300/400 (07/12)
Pedido do Kemay: "valida se a nossa fórmula de dano está correta" + sets 200/300/400 de todas as vocações.
- [x] `calculadora-dano.html`: crítico padrão 10/50, stances de EK/RP/Monk, auto do Monk +100%, nível mínimo nas armas, itens de mago que não contavam pro druid, Falcon Greaves/Fabulous Legs pro paladino, fix do render com perk inválido. Detalhes em DOCUMENTACAO-CALCULADORA.md (item 18).
- [x] 30 builds novas no banco (aprovadas, conferidas byte a byte). Rollback em tibiapanda_builds/builds-200-300-400-rollback.sql.
- [x] `index.html`: nomes das stances novas nas tags da build (STANCE_LBL).
- [ ] Push (Mike) + restart do serviço na VPS; testar no site com cache-buster.
- [ ] Testar no jogo o multiplicador do spender do Monk (termo por level que não está no TibiaWiki).
- [ ] Editor de builds (dc-editor.json) ainda não oferece as stances de EK/RP/Monk no seletor.
- [x] Builds-modelo 500 a 1000 refeitas (08/12, Kemay escolheu corrigir): ED/EK/Monk/RP com itens dentro do nível, mesmo padrão das 200/300/400, aprovadas; Elder Druid 600 criada. Master Sorcerer 500-1000 mantidas (já tinham guia), só crítico 90->50 e dano recalculado. Backup em backup.builds_modelos_20261208; SQL e rollback em tibiapanda_builds/modelos-500-1000*.sql.
- [ ] Builds-modelo "• Nível N" abaixo de 500 (ex.: Master Sorcerer 200/300/400) ainda na fórmula antiga.
- [ ] Master Sorcerer 500-1000: dano não cresce com o nível (800 usa 8 alvos no Rage of the Skies), padronizar se o Kemay quiser.
- [ ] Recalcular o dano gravado das builds publicadas com a calculadora nova (o número salvo é o da época).

## 🧮 Calculadora de dano com a roda nova (04/12)
Pedido da Kemay: a calculadora de dano estava com a roda antiga. Mesmos dados do planner oficial do Tibia.com usados no fix72.
- [x] `calculadora-dano.html`: fatias das 5 vocações no layout novo (Gem Vessel, Revelation Mastery, augments nas posições oficiais).
- [x] Dano & Cura da roda: revelação + **1 por fatia Gem Vessel completa** (antes era +1/+2 por domínio com gema). Conferido: o código da Kemay dá +7 como no planner oficial.
- [x] Fatia Revelation Mastery completa soma +125 no domínio, e o mod supremo Revelation Mastery soma +225; os dois contam pro estágio (inclusive Twin Bursts, beam stage e tier elemental).
- [x] Gemas: 4 gemas greater (mod supremo), liberadas com 3, 5, 7 e 8 fatias Gem Vessel completas. Mods supremos com os valores Grade IV oficiais. "Crit Extra Dmg geral" de EK/RP/ED/Monk agora entra no cálculo (antes o escopo não batia).
- [x] Site novo (/calcular/dano) usa esta mesma calculadora via /classico, então atualiza junto depois do push e do próximo restart do serviço na VPS (o /classico é clonado do GitHub quando o container sobe).
- [ ] Testar no site publicado e no site novo depois do push.
- [x] Bug da Kemay (04/12): os vessels lesser/regular abertos não deixavam encaixar gema. Agora os 8 vessels aceitam gema conforme liberam: mod básico 1 (lesser), mods básicos 1 e 2 (regular) e mods básicos + supremo (greater). Mods básicos são defensivos e não mudam o dano.

## 🎡 Roda do Destino pós-Winter Update 2026 (build 2026-12-03fix72)
Pedido da Kemay: "roda de habilidades do tibia foi atualizada e nossas builds não". Fonte: planner oficial do Tibia.com (Wheel of Destiny Planner) e notícia oficial do Winter Update.
- [x] Fatias novas: **Gem Vessel** (cheia: +1 Dano & Cura e libera 1 vessel) e **Revelation Mastery** (cheia: +125 pontos pro revelation do domínio). Vessel Resonance e afinidade de domínio saíram. Nomes e ícones das fatias atualizados por vocação.
- [x] Gem Atelier com **8 vessels** liberados na ordem lesser, regular, greater, lesser, greater, regular, greater, greater. Qualquer gema da qualidade certa vai em qualquer vessel. Gemas salvas no formato antigo (por domínio) migram sozinhas pro primeiro vessel livre.
- [x] Mods supremos (Grade IV) refeitos com os valores do planner oficial, incluindo o mod Revelation Mastery (+225). Onde a notícia e o planner divergem (ex.: Divine Barrage), vale o planner.
- [x] Druid: nomes dos domínios 1 e 3 estavam trocados.
- [x] Código do jogo: `assets/js/wheel-codec.js` reescrito em JS puro (sem WASM). Lê códigos novos (versão 1) e antigos (versão 0) e aceita link do planner. Testado ida e volta com o planner oficial (código da Kemay = 317 pts). O `wheel-codec-core.js` não é mais usado.
- [x] Builds salvas antes do update mostram aviso de "roda montada antes do Winter Update", na página e no editor (`wheelVer` gravado na build).
- [ ] Testar no site publicado com cache-buster depois do push (editor, página de build, importar/copiar código).
- [ ] "Copiar pro jogo" ainda não leva as gemas no código (só os pontos).
- [ ] Ícones de Gem Vessel/Revelation Mastery vêm da sprite do static.tibia.com (hotlink funciona; há fallback ◆/★).
- [ ] Editor no celular: a roda e os botões da fatia estouram a largura em 390px (já acontecia antes desta build).

## 🎄 XP/Skill de Natal na home (build 2026-12-02fix71)
- [x] Banner na home, acima de Eventos e Notícias: contagem até o início (23/12 às 06:00 de Brasília), depois "termina em" com barra de progresso; some sozinho no server save de 28/12. Botões para calculadora de EXP, exercise weapons e stamina. Datas do calendário de eventos do Tibia.com. Mockup aprovado pelo Mike (só o banner; faixa no topo e destaque no cartão de eventos ficaram de fora).
- [ ] Quando o Tibia.com publicar a notícia do evento, preencher `TP_XMAS.bonus` com o multiplicador oficial (o calendário só diz "mais XP e skill").

## 🏋️ Exercise e bosses (build 2026-12-02fix70)
- [x] Preços das exercise weapons atualizados pro reajuste de 01/10/2026 (TibiaWiki, vale pra todas, inclusive Exercise Wraps): Lasting 12.500.000 gp, Durable 1.562.500 gp, Regular 434.028 gp. Store igual (720/90/25 TC). Conversão TC padrão foi de 13.889 pra 17.361 gp/TC (preço NPC ÷ TC).
- [x] Miniaturas da calculadora de exercise: Shield mostrava espada e Fist Fighting mostrava clava. Agora mostram Exercise Shield / Exercise Wraps reais por tier (Lasting/Durable/Regular) via CDN wikia (`tpWikiImg`), com fallback pro ícone genérico do tier.
- [x] Link "Loot completo & localização (TibiaWiki)" dos bosses: nomes da kill statistics vêm com conector em maiúscula (Arthom The Hunter, The Voice Of Ruin, Tzumrah The Dazzler) e a wiki diferencia maiúsculas. Novo `tpBossWikiTitle()` põe conectores (of, the, in, a...) em minúsculo; `TP_BOSS_WIKI_TITLE` guarda exceções. Nomes de exibição não mudaram (o sprite da Exevopan depende do nome com maiúscula).
- [ ] Conferir no TibiaWiki BR se algum outro boss tem título diferente do nome do jogo (o BR bloqueou a checagem automática; a lista foi conferida no TibiaWiki em inglês, tudo ok).

## 📅 Agenda: editar/concluir/excluir (build 2026-11-30fix68)
- [x] Botões de gestão no card da lista (dono ou moderador): Editar data e detalhes, Concluir, Excluir. Concluir também na página do evento.
- [x] Concluir = ends_at agora (se ainda não começou, pede confirmação e ajusta starts_at).
- [x] Excluir/Concluir agora conferem se o servidor alterou alguma linha (antes dizia "apagado" mesmo sem apagar).
- [x] **Banco (aplicado 30/11 com ok da Kemay, migration events_select_for_manage_and_hide_ended):** a tabela `events` não tem policy de SELECT, então UPDATE/DELETE pela API afetam 0 linhas para todo mundo (testado com o usuário dono, em transação desfeita). Correção: `create policy ev_select_manage on events for select to authenticated using (creator_id = auth.uid() or is_moderator())` + filtro `ends_at > now()` no `tp_events_feed` para esconder concluídos.

## 🛒 Panda Trade (build 2026-11-30fix64)

- "Bazar da Panda" virou **Panda Trade** em todo texto visível (menu, home, título da página, moderação, notificações, report de bug). O id interno da página continua `bazar` (links `#bazar` e `#bz=` seguem funcionando).
- Saiu da home o card cinza "Bazar · Em breve".
- [ ] **Char Bazaar (filtro do bazar oficial de personagens: level, skills, preço)** — adiado, é bem mais complexo. Fica no backlog.

## 📊 Analytics por página (build 2026-11-30fix63)

- `showPage()` agora chama `tpTrackPage(id)`, que manda um `page_view` pro GA4 (G-W5SB3RZ98J) com `page_path` = `/<id da página>` e título = nome no menu. Antes o GA só via "Tibia Panda · Ferramentas…" porque o site troca de tela pelo `#`.
- A primeira carga da home não manda evento extra (o `gtag('config')` já conta). Trocar pra mesma página duas vezes seguidas não conta em dobro.
- Ver no GA: Relatórios › Engajamento › Páginas e telas, dimensão "Caminho da página". Os dados aparecem a partir do push.
- [ ] Deep-links (#build=, #event=, #user=, #noticia=) ainda não viram página própria no GA.

## ❄️ Winter Update + aviso de Tibia fora (build 2026-11-30fix62)

- **Aviso automático de Tibia fora do ar** (faixa laranja abaixo do menu, todas as páginas). `window.TP_MANUTENCAO` no index.html: `'auto'` (padrão), `'on'` (força o texto de `TP_MANUTENCAO_MOTIVO`) ou `'off'`.
  - Automático: `tibiaFetch` avisa sucesso/falha. Com 2 falhas seguidas, o site testa a internet do visitante buscando `/robots.txt`. Se nem isso vem em 6 s (ou `navigator.onLine` é falso), mostra "Sua conexão parece instável"; senão mostra "O Tibia está fora do ar ou instável". Qualquer chamada que volte com sucesso esconde o aviso.
  - Mensagens cinza de erro (Hoje no Tibia, notícias da home, página Notícias) e o "Online agora" mudam de texto enquanto o aviso está ativo (`data-tpdown`).
  - Visitante pode fechar no ×; fica fechado até fechar a aba.
- **Card do Winter Update 2026** na home, acima de Eventos oficiais. Some sozinho depois de `TP_WU26_ATE` (2026-12-14).
- **Página `#winterupdate`** com o resumo completo (Banner's Return, I Smell a Rat, Daily Reward, Bounties, Wheel/gemas, QoL). Texto nosso; crédito só Tibia.com e TibiaWiki (regra: não citar outros fansites).
- [ ] Conferir o texto com a notícia oficial de lançamento quando o tibia.com voltar (teasers são de antes do lançamento).
- [ ] Depois de 14/12: tirar o card e decidir se a página fica.

## 🐞 Revisão geral 29/11 (builds 2026-11-29fix43 e fix44)
- [x] fix51: página Membros virou busca de Guilds (lista do mundo + busca por nome + filtros de membro); erro de API agora explica (não encontrado vs TibiaData fora do ar).
- [ ] Espelho tibiadata.bytewizards.de responde 404 em tudo e o worker do Cloudflare deu 502 em 29/11: rever fallback.
- [x] fix50: Exercise Weapons redesenhada (mockup tela 5), link compartilhável #ew=..., custo por arma; páginas novas Stamina, Level e exp, Exp share.
- [ ] Bless e Treino offline: faltam fórmulas atuais confiáveis (TibiaQA é de 2019-2022). Conferir no jogo/TibiaWiki antes de fazer.
- [x] Calendário de eventos oficiais (fix52): card no topo da home com contagem regressiva. Datas em `TP_OFFICIAL_EVENTS` (index.html), atualizar a cada evento novo. Notícias oficiais (TibiaData /v4/news/latest) subiram para logo abaixo dos eventos em cards (fix53); data sem fuso corrigida. fix54: notícias do Tibia.com traduzidas automaticamente (Google gtx, fallback MyMemory, cache em localStorage). fix55: abas TibiaBR (WP REST API, CORS aberto, com imagem) e Tibia.com traduzido; padrão TibiaBR. fix56: notícias do Tibia.com com a primeira imagem da notícia (static.tibia.com, carrega sem bloqueio). fix57: página #noticias (Comunidade > Notícias) com lista do Tibia.com traduzida e leitor completo em #noticia=ID (HTML sanitizado, tradução por bloco, botão ver original). Cards da home abrem no nosso leitor. TibiaBR continua só título/resumo + link (conteúdo deles; republicar inteiro só com autorização). fix58: TibiaBR removido de vez (Kemay: TibiaBR tem associação com OTs; não usar como fonte). fix59: eventos automáticos — lê as notícias oficiais dos últimos 45 dias (TibiaData) e cria evento quando acha "between the server saves of X and Y"/"from server save X until server save Y" (Rapid Respawn, Double XP, Exaltation, Double Loot com nome/ícone próprios; outros usam o título da notícia). Cache 6h em localStorage. Horário = 10:00 de Berlim. Glossário tpTrFix corrige termos do jogo na tradução (Rapid Respawn, server save, Winter Update...). fix60: magias/criaturas/itens protegidos na tradução (lista da TibiaData /v4/spells + /v4/creatures, cache 7d, + DT_MARKET_IDS; troca por ZQXn antes do Google e devolve depois). Leitor traduz trechos de texto em qualquer nível (antes pulava <li> com sublista e ficava em inglês). Cache de tradução novo (tpTr2:). fix61: + nomes da Wheel (domínios, revelações, augments e convicções de dc-wheels.json, gem mods) e palavras com maiúscula grudadas no termo ("Divine Dazzle Chain", "Elite Bounty Tasks").
- [ ] Monetização: avaliar premium leve + doação com selo + pedido de fansite oficial CipSoft (sugestão 29/11, aguarda decisão).
- [x] fix49: Ctrl+K abre paleta de busca (ferramentas + personagem); spinners viraram o dado em pixel art; Personagem ganhou resumo de mortes (30 dias, PvP, quem mais matou, motivo em PT) e aba Nomes anteriores.
- [x] fix48: Exercise Weapons mostrava 0 gp/0 TC (custo só contava Lasting) e o seletor Cargas não mudava a quantidade.
- [x] (fix50) Exercise Weapons: link compartilhável, preço em R$/TC por mundo, todas as skills por vocação, polir visual (fonte mono, slider laranja, % duplicado). Comparado com Intibia.
- [ ] Topbar estoura (scroll horizontal) em telas ~950px (.tp-tn-right).
**Corrigido:**
- Imagens do TibiaWiki BR (tibiawiki.com.br) estavam todas bloqueadas por hotlink: miniaturas de NPC da Entrega, Bestiário (12 em branco), ícones de magia, arma no herói da home e itens do Bazar. Fonte primária agora é o wikia direto com hash (`itemImgUrlAlt` / `window.tpWikiImg`).
- Imbuements: `onerror` da miniatura gerava `TypeError` (parentNode null) em loop.
- Hunt Finder: perfis antigos com `main_char` = UUID preenchiam o campo com o ID e davam HTTP 404. Agora resolve pro nome ou não preenche.
- Celular: chip do usuário logado estourava 94px no topo (scroll lateral em todas as páginas). Nome some abaixo de 520px.
- Entrega: nomes "Spellweaver'S Robe" / "Spellbook Of Mind Control" exibidos corretamente.

**Corrigido em seguida (build 2026-11-29fix44):**
- Página **Membros** religada: `loadGuild()` roda ao abrir `#members`/`#about-guild` (estava órfã e quebrava por IDs que saíram da home). Entrou no menu Comunidade › Membros da guild. Testado: 320 membros.
- `main_char` em UUID: o banco já estava certo (1 perfil com main_char, por nome); o problema era o **perfil em cache no navegador**, que só era relido no login. Agora o perfil é ressincronizado do Supabase ao abrir o site logado. Nenhum dado do banco foi alterado.
- Política de **Privacidade** e de **Cookies** atualizadas (29/11) mencionando Google Analytics e Microsoft Clarity como cookies de medição, e como bloquear.

## 🧭 Roadmap atual (out/2026)

### 🟢 Entregue recentemente — Bosses, Eventos, UX (out/2026)
- **Card de boss enriquecido** (busca ao vivo da TibiaWiki/Fandom com cache, dados reais):
  - 📣 **Mensagem de raid** — lê `{{Message|type=server}}` **e** `{{Raid Message|HH:MM:SS|...}}` (sequência cronológica, estilo exevopan): Orshabaal/Morgaroth/Ghazbaran etc.
  - ⚔️ **Loot relevante** (TibiaData quando tem) + link TibiaWiki.
  - 🔁 **Respawn** — intervalo típico (`TP_BOSS_IV`, calibrado pela comunidade) + "visto há Xd" + "~Xd p/ liberar" / "pode nascer já".
  - 📍 **Localização com minimapa TibiaMaps embutido** — tiles reais, marcador do spawn, troca de andar (▲▼), coordenadas ao mover o mouse, link "Tela cheia".
  - ⭐ **Marcadores do TibiaMaps** (`markers.json`, 6.398 marcadores, cache) — spawn/escadas/flags/`?`/POIs por andar, com descrição em tooltip (ex.: "Fleabringer possible spawn location").
- **Página de Bosses**: ordenar por chance (default), filtros em pills; herói da home com "caçados hoje" + Boostados + Rashid do dia ("Hoje no Tibia").
- **Eventos/Agenda**: editar na página do evento; anfitrião apaga qualquer comentário e remove jogador (RPC `SECURITY DEFINER`); confirmação no estilo do site (`tpConfirm`); refresh visual (card/kanban/vocações, sem serifa); cabeçalho capa-ready + contagem regressiva.
- **UX geral (review)**: menos topo em todas as páginas, header mobile ok, gates padronizados, estados vazios convidativos, espaçamentos.

### 🟢 Entregue recentemente — Admin, Builds & Calculadora (06/10)
- **Painel Admin virou console (bz29–bz37)** — abas: **Visão geral** (dashboard de pendências), **Aprovações** (builds + fotos), **Bugs** (triagem), **Usuários** (busca com autocomplete + atribuir cargos Admin/Editor/Moderador e categorias de editor), **Jornada** (editar capítulos: título, nível, coins, conquistas por vocação), além de Bosses/Fundos/Gamificação. Gate server-side: ninguém vê o Admin nem a Moderação sem permissão (re-check via `tpCheckBuildAdmin`/`checkMod`, mesmo forçando flags no cliente).
- **Server-side (LIVE):** `jornada_chapters` com RLS (era buraco: anon tinha INSERT/UPDATE/DELETE → qualquer um mexia nos requisitos da jornada) — leitura pública, escrita só admin; tabela `bug_reports`; RPCs `tp_admin_find_users` + `tp_admin_profiles_by_ids` (SECURITY DEFINER, checam admin/mod) pra busca de usuários funcionar com RLS.
- **Editor de builds — seletor de Munição (bz38)** — faltava no editor: toda build de distância saía com `ammo:null` e o **dano saía subestimado** (a besta atirava "pelada", só atk 10). Agora tem o seletor (bolts/flechas), assume uma munição padrão quando falta, e recalcula ao salvar. (bz39: corrigido o emoji 🎯 da seção, que vazava como texto `U0001F3AF` e empurrava os nomes.)
- **Calculadora — modelo de dano/turno corrigido** — `dano/turno` agora conta o **auto-attack cheio todo turno + 1 spell por turno** (média ponderada pelo ratio), em vez de diluir o auto na média. Alinha com o modelo da **tibiatools.io** (mesma engine/fork do exivabuild; validado spell-a-spell: auto/barrage/sudden death batem 1:1). Só afeta vocações com auto na rotação (**knight/paladin/monk**); **sorcerer/druid ficam idênticos** (rotação só de spells). Recalculadas as **31 builds** afetadas no banco (ex.: paladino de besta 891→1781; pico Monk 1050pts = 7610). _Obs.: motor commitado, vale no ar após o push; a lista de builds já lê o dano novo do banco._
- **Descrições de build padronizadas** — guia dividido nos campos certos (summary / 🎯 prioridades / insights-chave) em vez de um parágrafo só; spells viram ícone automaticamente via `gmd()`. Liga com o item 1 (padronizar builds).

### A. 👥 Comunidade & Guilds — NOVO (foco estratégico)
**Objetivo:** virar o hub social do Tibia BR, não só ferramentas — guildas e comunidades por servidor, integradas a acessos, soul cores e bosses.
- [ ] **Espaços de guilda** — cada guilda tem sua comunidade: membros (verificados por personagem), mural/feed, eventos da guilda (já temos eventos de guild), cargos (líder/vice puxados do Tibia.com).
- [ ] **Multi-servidor** — comunidades por mundo; um usuário participa de guildas/mundos diferentes; navegação por servidor.
- [ ] **Acessos integrados** — gate de conteúdo por guilda/cargo (ex.: agenda de boss da guilda só pra membros).
- [ ] **Soul Cores integrados** — rastreio/compartilhamento de soul cores (Bosstiary/soul pit) por membro e por guilda: quem já tem, o que falta, metas coletivas. _Definir fonte:_ input manual verificado vs. leitura do char no Tibia.com (se exposto).
- [ ] **Bosses por guilda** — agenda/rotação de boss da guilda ligada ao boss tracker (quem vai, split, histórico). Liga com "Meu Tracker + rotação de boss" (item E).
- _Definir:_ modelo de dados (tabelas guild/membership/roles no Supabase), verificação de liderança, privacidade (público vs. só-membros), moderação.

### B. 🌱 Desenvolvimento de comunidade — NOVO
**Objetivo:** dar motivos recorrentes pra galera voltar e interagir.
- [ ] **Feed/mural social** — posts, comentários, reações; destaque de conquistas (boss raro, build, hunt recorde).
- [ ] **Perfis sociais mais ricos** — vitrine de personagens verificados, conquistas, participação em eventos/sorteios.
- [ ] **Rankings da comunidade** — mais ativos, mais eventos, mais bosses (liga com gamificação, item C).
- [ ] **Notificações** — evento da guilda, boss prestes a liberar, resultado de sorteio/missão.
- _Definir:_ o que incentiva interação saudável; moderação; anti-spam.

### C. 🎮 Gamificação, Sorteios & Missões — REVISAR/MELHORAR o que já temos
**Hoje:** Panda Coins (economia), Store, ideia de sorteio de 1k e premiação em eventos — falta amarrar num sistema coerente.
- [ ] **Missões feitas em game, revisadas no site** — o jogador cumpre no Tibia (matar X boss, completar quest, atingir level/skill) e **comprova no site**; a revisão (automática via Tibia.com onde der, manual/admin onde não der) libera recompensa em Panda Coins. _Definir:_ catálogo de missões, prova aceita, anti-fraude, quem revisa.
- [ ] **Sorteio semanal + mensal** (evoluir o "sorteio de 1k") — cadência fixa, métrica de elegibilidade (atividade: eventos, missões, presença), bilhetes por atividade, sorteio auditável, entrega automática.
- [ ] **Animação de baú abrindo** na entrega (sorteio, missão, prêmio de evento, compra na store) — ref. baú da store do Tibia; componente reutilizável.
- [ ] **Premiação em eventos (250/500/750 PC)** — decidir quem banca (site credita vs. saldo do host), escolha de ganhador, anti-abuse, limite.
- [ ] **Métrica única de "ativo"** que alimenta rankings + elegibilidade de sorteio + missões (fonte de verdade da gamificação).
- [ ] _Menor:_ esconder widget "PANDA COINS —" no topo da Store quando deslogado.

### D. 🐲 Bosses (pendências)
- [ ] **Bosses de Alavanca** — repaginar a aba (hoje "sucateada").
- [ ] _Menor:_ respawn como faixa min~max (se tivermos o dado); opção de trocar de servidor (hoje fixo Gentebra).

### E. 📊 Hunt Analyser / Performance / Análise de PT
- [ ] **Performance: filtrar por personagem** (hoje não filtra por boneco).
- [ ] **Análise de PT: editar o nome do local** (ficou errado) + **deduplicar hunts iguais** (mesmo spot vira várias linhas).
- [ ] **Comparador por dia**: separar por PT/personagem (hoje mistura hunts e pessoas diferentes).
- [ ] **Meu Tracker (bosses) → juntar com o analyser** pra medir **rotação de boss** (quando/onde cada boss foi feito). Liga com Guildas (item A).

### F. 🧭 Jornada do personagem por vocação
- [ ] Trilha de quests/progresso **por vocação** do personagem verificado (ex.: só EK vê a trilha de EK). Exige char verificado no site com a vocação certa.

### G. 📅 Eventos / Agenda (pendências)
- [ ] **Capa (imagem/banner)** pros eventos — upload do host vs. biblioteca por tipo; onde armazenar (Supabase Storage?); recorte padrão; fallback por tipo. O cabeçalho já está pronto pra receber a imagem.

### H. 🛒 Bazar / Marketplace — NOVO (em mockup; grátis agora, monetização depois)
**Estratégia:** tudo grátis pra **validar a plataforma**; nunca esconder dados (≠ ExevoPan Pro, que tranca "investido"/filtros/alertas). Pagar só pra **aparecer** (destaque), não pra ver — de preferência com **gems da Panda** (Pix como opção futura via gateway). Diferencial vs. TibiaTrade/ExevoPan = **confiança** (char verificado + karma). Mockups em `Downloads/tibiapanda_mockups/`.
- [ ] **Bazar da Panda (itens/casas/serviços)** — classificados P2P Vendo/Procuro; char verificado + karma, contato pelo **DM interno** + notificação no sino; moderação; expira 30d (renovar/vendido); avaliar karma pós-negócio; página do anúncio com atributos do item em **chips** (anti-TibiaTrade) + link pro Market Tracker. Só troca **in-game**. Mockup: `bazar-completo.html`.
- [ ] **Bazar de Personagens (agregador do Char Bazaar oficial)** — QUER FAZER, **falta infra**. _Pesquisa out/2026:_ CipSoft **não tem API** e **TibiaData não cobre** o bazaar → única fonte = HTML do tibia.com **atrás de Cloudflare** = **scraping** (worker always-on + **proxies rotativos** + manutenção quando o layout muda; **edge function do Supabase não serve**). Rodar no **VPS** é a opção; dá pra **forkar o scraper open-source do ExevoPan** (reuso liberado). **Interim viável:** _vitrine leve_ — user cola o **link do leilão** → Panda puxa só aquela página (1 req + cache, mesma técnica da verificação de char). Lance continua no **leilão oficial (↗)** — só CipSoft transfere char. Mockups: `bazar-personagens.html` (feed estilo ExevoPan, stats completos) + `card-patrocinado.html` (destaque dourado). Destaque/boost já desenhado pra plugar depois.
  - _Estratégia de lançamento (nota):_ **não** bootstrapar na API interna do ExevoPan pra depois cortar/cobrar (pega mal na comunidade + instável + bloqueio). Se quiser o feed completo antes do VPS, **falar com o dev (xandjiji)** p/ aval (Unlicense). Validar com **vitrine leve**; Pro = monetizar **destaque/apoiador**, nunca trancar dados.

---

## ✅ Feito — Builds & Roda do Destino

### Arquitetura de dados
- **Catálogo unificado** extraído do `DC_DATA` da calculadora:
  - `assets/data/dc-catalog.json` (~798KB) — display público: ícones de equip, armas usadas, spells, shapes, stances, aliases.
  - `assets/data/dc-editor.json` (~3,5MB) — editor (sob demanda): objetos completos de equip/arma, árvores de proficiência, ícones (1184 = equip + todas as armas), shapeOpts/shapeIcons, e mapas de alias `nid`/`nnm`.
  - `assets/data/dc-wheels.json` (~1,0MB) — arte real da Roda do Destino (fundo + sprites + moldura) + `greaterGems` (mods supremos por vocação), carregada só no editor.

### Roda do Destino — código oficial & editor (30/09)
- **Import/Export do código oficial do jogo** (o "planner code" do Tibia): codec real extraído (WASM `SkillwheelPlanner`) e embutido localmente.
  - `assets/js/wheel-codec-core.js` — módulo Emscripten auto-contido (codec compilado).
  - `assets/js/wheel-codec.js` — API `importarDoTibia()` / `copiarProJogo()`.
  - Editor: campo + botões "📥 Importar do Tibia" e "📤 Copiar pro jogo".
  - Mapeamento fatia Panda ↔ `EGridTile` validado como isomorfismo de grafo (48 arestas). Round-trip exato (Node + headless HTTP).
- **Bug de seleção de fatias corrigido**: a roda usa a **adjacência real do jogo** (radial + lateral, cruzando quadrantes), derivada do codec; cascade virou flood-fill do centro. Fatias com vizinha preenchida agora liberam.
- **Gemas/vessels somam Dano & Cura** (Vessel Resonance): +1 lesser/regular, +2 greater; total na linha "Dano & Cura da roda" (editor e display).
- **Dropdown de mod supremo** virou `<select>` no padrão dos demais, com a lista correta de runas por vocação (`greaterGems`).

### Display da build (1:1 com o motor)
- Renderiza 100% dos dados **ao vivo** (`data.b`): atributos, proficiências + shapes, rotação, equipamento, roda, tags.
- **Aposentadoria do BDET**: quando há dados ao vivo, o snapshot "baked" antigo é ignorado → dano/postura/tags não divergem mais.
- **Dano 1:1** com a calculadora, validado headless (MS 2.706 · ED 4.224).
- **Shapes**: o perk mostra o **ícone real** do shape, com badge ✷ e o %.
- **Roda do Destino**: imagem pré-renderizada 1:1 da calculadora; fallback SVG.
- **Tags de elemento** automáticas (postura/arma).

### Editor nativo (Fase 2)
- Set com picker de itens + ícones reais (alias `nid`/`nnm`).
- Arma com picker + ícone; embute `b.weapon.icd` na build.
- Proficiência dirigida pela arma; shapes editáveis com ícone real (máx 2).
- Roda com arte real, interativa (clique + painel −máx…+máx), contiguidade e trava por nível; brilho dinâmico dos cantos/beads por estágio.
- Postura → atualiza tags. Rotação editável (repetição + reordenar). Dano recalculado no save (iframe oculto da calc).

### Lista de builds
- Ícone real da arma; tags de elemento pela postura/arma.

---

## 📋 Backlog — Builds & Ferramentas (detalhado)

### 0. 🗺️ MAP EDITOR — (o Kemay quer as ferramentas abaixo ANTES)
- Priorizar o editor de mapa (`mapa_editor.html` + `mapper-pack`). Definir escopo (o que falta / o que melhorar) e executar.

### 0b. 🛠️ Ferramentas do site — melhorar (inspiração tibiadozero) — ALTA
O Kemay achou o tibiadozero.com.br e quer elevar as nossas ferramentas ao mesmo nível. Já temos as páginas (`delivery`, `bosses`, `imbuements`, `huntfinder`, charm calc, market) e já usamos a **TibiaData API** (21 refs) como fonte.

- **Entregas / itens da weekly** (nossa: página `delivery`):
  - ✅ **Miniaturas quebradas — CORRIGIDO (30/09):** a causa era o proxy `wsrv.nl` ter parado de servir imagens do wikia (fandom). `itemImgUrl` agora usa `tibiawiki.com.br/wiki/Special:FilePath/` **direto** (sem proxy, sem hash), com fallback pro wikia direto. Corrigiu de uma vez Task Delivery, Imbuements e o loot do Hunt Finder.
  - ✅ **Enriquecida (30/09):** agrupamento por **NPC** comprador (Rashid/Yasir/Djinns/Telas/Gladys/Esrik-Pompan/Flint) com local/quest + filtro por NPC; **Rashid do dia** (calculado pelo server save 10:00 Europe/Berlin, rotação da TibiaWiki); **faixas** (Muito Alto/Alto/Médio/Baixo) com backfill do preço NPC; **Verificar loot** (cola o log e filtra só os de entrega).
  - ✅ **Redesign em cards (30/09):** layout em **cards colapsáveis por NPC** com **miniatura do NPC** (tibiawiki Special:FilePath), grade de itens (ícone/nome/preço/conselho), colunas de grupo/qtd revisadas, filtro por faixa + legenda. **Preço ao vivo** puxado **automaticamente** ao abrir. **Motor Market-vs-NPC**: compara a oferta de compra do market com o preço do NPC e aconselha "Vale mais no Market" ou "Melhor vender ao NPC".
  - ✅ **Catálogo completo (30/09):** **478 itens** (paridade com o tibiadozero). Adicionados os 28 itens do Yasir que faltavam, com valor e **market id reais** (resolvidos via `api.tibiamarket.top/item_metadata`) — preço ao vivo funciona neles.
  - ✅ **Miniaturas (30/09):** corrigido o bug do apóstrofo ("'S"→"'s") + carregamento via IntersectionObserver (não estoura o rate-limit da wiki). Override confirmado pro "Hand". _Sobram 2 sem imagem (Rod, Darklight Core) — nome do arquivo na wiki não é derivável; não inventei._
  - _Menor:_ backfill de `v` pros poucos itens do Yasir ainda com v:0; drops/qtd dos 28 itens novos (hoje sem essa info).
- ✅ **Boss statistics por servidor (30/09)** — reescrita. Catálogo completo (**98 bosses raros**) por **categoria** (Bosstiary), **"visto há X dias"** do nosso histórico próprio + **"caçado hoje/semana"** do kill statistics oficial ao vivo, filtro por categoria + ordenação, banner de caçados hoje.
  - **Pipeline de histórico (novo, Supabase):** tabela `boss_kills_daily` + função `snapshot_killstats` (HTTP server-side via extensão `http`) + **pg_cron diário às 07:55 UTC** (pouco antes do server save) + RPC `boss_activity` (anon). Começou a coletar em 30/09 — precisão cresce a cada dia.
  - **Bootstrap (30/09):** o "último visto" dos 98 bosses foi semeado a partir do tibiadozero (que deriva do mesmo kill statistics oficial), então o "visto há Xd" já sai preciso hoje em vez de esperar semanas. Daqui pra frente o cron atualiza sozinho. _Obs.: só semeou o last-seen (1 data/boss); o histórico completo por dia vem do nosso cron._
  - ✅ **Chance ao vivo + dots (30/09):** intervalo típico de spawn por boss calibrado 1x da comunidade (tibiadozero) → chance computada **ao vivo** pelo nosso "visto há Xd" (atualiza sozinha, refina com o histórico). Dots verdes (X/5) + % por boss, ordenação por Chance. Os bosses sem calibração mostram "coletando".
  - ✅ **Mortos Ontem + miniaturas + densidade (30/09):** sidebar "Mortos Ontem" (RPC expõe `yday`; 29/09 semeado como bootstrap, real a partir de amanhã); miniaturas via exevopan (primário) + fallback tibiawiki (trocado do wsrv quebrado); cards compactos com layout de sidebar estilo tibiadozero.
  - _Menor:_ opção de trocar de servidor (hoje fixo em Gentebra); podar `boss_kills_daily` (>200 dias). Ref: https://tibiadozero.com.br/ferramentas/boss-tracker/Gentebra
- ✅ **Custo de imbuements (30/09)** — a nossa já era mais completa que a do tibiadozero (24 imbuements por categoria, **preço de market ao vivo automático** dos materiais + do Gold Token, comparação market × token). O bug real era a **taxa do shrine defasada** (25k/50k/100k). Corrigido pros valores atuais pós-update de Verão 2025: **Basic 7.500 · Intricate 60.000 · Powerful 250.000 gp** (preço fixo + sucesso garantido). O "Total 20h" do calculador agora bate. Ref: https://tibiadozero.com.br/ferramentas/custo-imbuements
  - _Menor:_ revisar quais imbuements são trocáveis por Gold Token pós-2025 (hoje só vampirism/void/strike) e as contagens de token.
- **Hunts / Hunt Finder** (nossa: `huntfinder`) — ajustar com curadoria melhor (liga com o 2c: faixas coerentes, solo/PT). Ref: https://tibiadozero.com.br/hunts
- ✅ **Market tracker (01/10)** — ferramenta nova (`markettracker`, no menu Ferramentas). Busca em **5121 itens tradeáveis** (`assets/data/market-items.json`, índice gerado do `item_metadata`), consulta o **Tibia Market Tracker** (`api.tibiamarket.top`) por `/market_values` (atual) e `/item_history` (série do mês) e mostra: **venda** (maior oferta de compra) × **compra** (menor oferta de venda), médias do mês (venda/compra), volume (vendidos/comprados), traders ativos, maior venda, e um **gráfico SVG** de tendência do último mês (2 linhas, conecta os pontos com oferta). Mundo = **seletor global do topo**; recarrega ao trocar de servidor. Autocomplete com teclado, miniatura real do item. Ref: https://tibiadozero.com.br/ferramentas/market-tracker
  - _Menor:_ itens-moeda (Crystal/Tibia Coin) não estão no índice do market (não são tradeáveis no market); sem toggle de período no gráfico (hoje = últimos ~13 snapshots do mês).
- ✅ **Transferência de servidor / arbitragem entre mundos (01/10)** — ferramenta nova (`servertransfer`, no menu Ferramentas). Compara o **/market_values real** de dois mundos (api.tibiamarket.top, 1 request por mundo = market inteiro) e lista os itens com **lucro**: compra barato na origem, transfere o personagem (que leva o inventário/depot junto) e vende caro no destino. **3 estratégias** fiéis ao tibiadozero: _sem risco_ (compra+venda instantânea), _moderado_ (compra instantânea + oferta de venda), _alto_ (oferta nas duas pontas). Filtra por **volume ≥ 10/mês nas duas pontas** (liquidez real), dimensiona a **quantidade** pelo orçamento em **Tibia Coins** (convertido pela cotação da TC na origem) e pela liquidez mensal. Tabela **ordenável** (lucro/un, ROI, qtd, lucro total, volume), 96 mundos, troca origem↔destino, miniatura real do item. Validado Gentebra→Antica (224 oport. sem risco, 1154 risco alto — números reais). Ref: https://tibiadozero.com.br/ferramentas/transferencia-servidor
  - _Menor:_ a API só expõe a melhor oferta (não o livro ±15% que o tibiadozero cita); usamos best-offer, honesto e padrão. Custo fixo da transferência (750 TC) é citado na nota, não descontado por item.
- **Timers** (nova; ainda não temos) — criador de cronômetros personalizados pra cooldowns, respawns e eventos. Campos: Nome (opcional), Tempo (mm:ss), Auto-replay, Som de alerta, Falar nome ao completar (TTS); timers com sprites de monstro/item. Saída: contagem regressiva ativa + alerta sonoro/TTS ao zerar. Ideia nossa: presets úteis (respawn de hunt, janela de boss, server save, cooldown de exercise) + sprites via tibiawiki. _Kemay pediu pra colocar no backlog (01/10)._ Ref: https://tibiadozero.com.br/ferramentas/timers · Outra referência (hunt timers): https://tibiawatch.com/dashboard?tool=hunt-timers (Kemay, 06/10)
- **Calculadora de charms** (nossa: charm calc) — **backlog** (o próprio Kemay marcou). Ref: https://tibiadozero.com.br/ferramentas/calculadora-charms

### 1. Refinar o conteúdo das builds — EM FOCO (você)
- Revisar set, roda, rotação e guia de cada build; padronizar copiar/colar entre builds.
- (Base técnica pronta: editor nativo + dano 1:1 + import/export da roda.)

### 2. Editor de builds — bugs mapeados (30/09, executar depois)

**a) ✅ FEITO (30/09) — Roda "não salvava" (visual).**
- Era a **imagem pré-renderizada** estática `assets/builds-wheel/{id}.webp` que o display usava e não era regenerada no save. O dado sempre salvou (`data.b.wheelPts` via `tpBESave` → PATCH).
- Fix aplicado: o display agora renderiza a roda **ao vivo** de `data.b.wheelPts` (`_beRichWheelSvg` readonly) — edições aparecem na hora e o webp estático foi aposentado.
- _Pendente (menor):_ confirmar o **cálculo de dano** no save (`_beCompDano` via iframe) reflete a roda; a D&H de vessel hoje é só display, não entra no dano.

**b) ✅ FEITO (30/09) — Proficiência não aparecia (ex.: Cobra Wand).**
- Era o display resolvendo a árvore pelo `TP_PTREE` pequeno em vez do índice completo.
- Fix aplicado: novo `assets/data/dc-proftrees.json` (443 árvores + 184 ícones), carregado sob demanda; o display resolve árvore e ícones no completo com fallback pro `TP_PTREE`/`TP_PICON`. Validado com a build Cobra Wand (8 tiles, ícones reais).
- _Opcional:_ backfill de `weapon.pc` no save.

**c) ✅ FEITO (30/09) — Fatias travadas mesmo com vizinha preenchida.**
- Causa: o `TP_ADJ` vinha de uma derivação que **perdia as arestas laterais dentro do mesmo quadrante** (fatias consecutivas do mesmo anel). A regra real do jogo (confirmada no codec) é adjacência **visual**: radial (par nos dois sentidos) + vizinhas consecutivas do mesmo anel (cíclico, cruzando quadrantes).
- Fix aplicado: `TP_ADJ` recalculado com a adjacência completa. Validado vs o codec (0 divergências em 112 checagens) e sem regressão no cascade/lateral. Fatia com vizinha do mesmo anel preenchida agora libera.

### 2b. Botão "＋ Criar nova build" na lista — BACKLOG (até validar tudo)
- CTA "Criar nova" na página de Builds (admin) abrindo o editor nativo com build vazia. Segurar até o editor estar 100% validado.

### 2c. Meta de Hunts — retirada do ar (revisitar no futuro)
- Retirada em 30/09: nav removida (bottom-nav + mega-menu) e rota `#huntmeta` redireciona pra home; a seção e `tpHuntMetaInit` **continuam no código** pra reuso.
- Por que saiu: a página não tinha função clara.
- Antes de voltar, resolver: faixas de nível muito díspares; margens de erro grandes; não distingue **solo vs party**.
- Ideia: **agregar ao Hunt Finder** com curadoria melhor (dados reais, faixas coerentes, solo/PT).

### 2d. Sistema de gemas completo (Atelier de Gemas) — parcial
- ✅ **Tier liberado agora vem do CODEC real** (`vesselLevels`): depende da **forma** da alocação, não só do total (ex.: Beam com 3 vessels = greater; Lord com 1 = lesser). O editor recalcula ao editar/importar e ajusta o dropdown; o gating por estágio (errado) foi aposentado.
- ✅ **Ícones reais das gemas (30/09)**: 15 imagens oficiais da wiki (lesser/regular/greater × Mystic/Sage/Marksman/Guardian/Spiritualist) em `assets/data/gem-icons.json` (WEBP data-URI, keyed `tier_vocação`), carregadas sob demanda (`tpLoadGemIcons`) e resolvidas por `_tpGemIcon(voc,tier)`. Editor e display da roda mostram a gema certa por vessel; fallback pro ícone único antigo.
- ✅ **Mods básicos (30/09)**: menor = 1 básico · média = 2 básicos · maior = 2 básicos + 1 supremo. Dados **reais** — valores exatos do codec do jogo (`getAvailableBasicModsPos1/Pos2`) cruzados com os nomes da TibiaWiki (Basic Mod, 13.30), em `dc-wheels.json` (`basicPos1` 20 + `basicPos2` 30 por vocação, Grade IV). Editor mostra os selects conforme o tier (2º slot não repete o 1º); display lista os mods de cada vessel.
  - **Dano**: os mods básicos são **defensivos** (resistências, HP/Mana/Capacidade, mitigação) — **não alteram o dano ofensivo**, então (corretamente) não entram no cálculo de dano. Só a D&H de vessel e o supremo de revelação tocam ofensiva; a D&H de vessel ainda é display (ver 2a).
  - Refs: https://www.tibiabr.com/23347/atelier-de-gemas/ · simulador de revelar gemas (Tibia do Zero).

### 2e. ✅ FEITO (30/09) — Contador de pontos movido pra cima da roda
- Estava sobreposto no centro da arte. Agora fica num cabeçalho acima da roda (editor: usados / limite do nível; display: pts na roda).

### 2g. ✅ FEITO (30/09) — Botão "Copiar código pro jogo" na roda consolidada
- O display read-only da build agora tem o botão pra gerar e copiar o código oficial (antes só existia no editor).

### 2f. Miniatura da roda "errada" — a confirmar
- Precisa apontar **onde** (qual tela) a miniatura aparece errada e **o que** está errado (arte diferente do build / fills errados / imagem estática antiga). Candidatos: fallback `tpWheelSVG` (webp) pra builds **sem** `wheelPts` salvos; flash do webp antes do `__DWH` carregar. Confirmar com o Kemay.

### 3. Segurança — hardening (não urgente; nenhum buraco aberto hoje)
Auditoria de 30/09: RLS ligado nas 41 tabelas, políticas da `builds` corretas (só dono edita/apaga), sem `service_role` no código/histórico, RPCs sensíveis checam `auth.uid()`. Itens de endurecimento:
- **`SET search_path`** em `builds_touch` e nas funções `SECURITY DEFINER` (migração não-destrutiva; corrige o aviso do linter do Supabase).
- **Ativar proteção contra senha vazada** (HaveIBeenPwned) em Authentication → Policies no painel do Supabase.
- **Confirmar visibilidade do repo** no GitHub (o site é público de qualquer forma; privado protege o histórico).
- **Investigar a 2ª referência de projeto Supabase** no código (`buxgrdbsynsvajxonqhf`) — confirmar o que é / se deve sair.
- (Opcional) Auditar caso a caso o corpo de cada RPC `SECURITY DEFINER`.

### 4. Estrutura & manutenção do repo — ver `docs/REVISAO-ESTRUTURA.md`
- **Alto valor / risco baixo (pode já):** `.gitattributes` + Git LFS pra binários novos; apagar `_to_delete/` (57MB, já ignorado); `git gc --aggressive`.
- **Alto valor / decisão:** tirar assets pesados (GIFs de spell 38MB, outfits-pack 101MB, mapper-pack 18MB) do repo (assets repo / Release / CDN); otimizar GIFs → webp/mp4; reescrever histórico (`git filter-repo`/BFG) pra derrubar os 333MB de `.git`.
- **Incremental:** extrair blocos de dados e JS inline do `index.html` (19k linhas) pra `assets/`.
- Documentar/automatizar o script que gera os `dc-*.json` a partir do `DC_DATA` da calc.

### 5. Estrutura da página estilo Blitz.gg — MÉDIO
- Hierarquia estilo Blitz: "tier/confiança" no topo, matchups / onde caçar, variações por contexto, decisão-primeiro.

### 6. "Prioridades & o porquê" a partir da rotação — MÉDIO
- Derivar da rotação salva (marcar magia → miniatura + variação de elemento/padrão).

### 7. Cobertura de vocações — BAIXO
- Expandir de MS/ED para EK/RP/Monk quando o conteúdo amadurecer.

---

## 🔎 SEO & descoberta

**Feito (out/2026):** `sitemap.xml` + `robots.txt` na raiz (home + `calculadora-dano.html`); Google Analytics (gtag.js, `G-W5SB3RZ98J`).

- [ ] **Roteamento por path real** (`/huntfinder`, `/bosses`, `/bestiary`…) no lugar do `#hash`, pra cada ferramenta indexar como página própria no Google. Técnica SPA do GitHub Pages: `404.html` que redireciona + `history.pushState` + `<link rel="canonical">` por página; depois expandir o `sitemap.xml` com essas URLs. _Risco:_ mexe no roteamento que já funciona — testar bem.
- [x] ~~**Política de cookies/privacidade:**~~ feito 29/11 — atualizar `#cookies` e `#privacy` mencionando o Google Analytics (cookies de medição) e o Microsoft Clarity (gravação de sessão/mapa de calor) — hoje o texto diz "sem analytics de terceiros".
- [ ] _Menor:_ `<title>`/meta description e Open Graph por página quando o path routing existir.

## 🔗 Ferramentas de referência (inspiração)
- **Simulador de revelar gemas** (Tibia do Zero): https://tibiadozero.com.br/ferramentas/simulador-revelar-gemas — referência forte pro sistema de gemas / Atelier (item 2d).
- **Atelier de Gemas** (TibiaBR): https://www.tibiabr.com/23347/atelier-de-gemas/ — mecânica oficial dos mods básicos/supremos.
- **Hunt Timers** (TibiaWatch): https://tibiawatch.com/dashboard?tool=hunt-timers — referência pro item **Timers** (cronômetros de respawn/boss/cooldown). _Kemay apontou (06/10)._

## Notas técnicas
- Regra permanente: **sempre recalcular o dano** com o equipamento escolhido ao criar/editar (salvo em `builds.dano`).
- Índices das fatias da roda são **1:1** entre `TP_WHEEL` (site) e a calculadora; a adjacência real (radial+lateral) e o mapa fatia↔`EGridTile` estão em `assets/js/wheel-codec.js`.
- Deploy: repo `pandas-do-bambuzal` (GitHub Pages). Commits feitos no device; o push é manual.

## 🏠 Home reorganizada (fix65)
- [x] "Crie sua conta grátis" / progresso subiu pra logo depois do Acesso rápido (pedido do Kemay)
- [x] Card do Winter Update compacto (resumo + chips)
- [x] Eventos e notícias lado a lado no desktop
- [x] Grade com todas as 24 ferramentas em 5 categorias (Caçar, Calculadoras, Personagem & mundo, Mercado & economia, Comunidade); hero "24 ferramentas"
- [x] Função tpGo(id) abre a tela e chama o init certo
- [x] Rodapé mostra o build real (TP_BUILD), tags "Novo" antigas removidas
- [ ] Pedidos na fila: ferramentas Charms, Charm route e Perk shaping; página de apoio

## 📐 Home: eventos e notícias alinhados (fix67)
- [x] No desktop, Eventos e Notícias viram dois cards da mesma altura, com título na mesma linha; notícias em lista compacta (miniatura à esquerda, resumo em 2 linhas). Celular sem mudança.

## 🐛 Bug "Não consigo add meu char, aparece Não encontrado" (Garmond Sharpeye, 27/11), build 2026-12-01fix69
- Causa: a edge function `character-verify` responde `char_not_found` pra QUALQUER falha do TibiaData (fora do ar, 502, timeout), sem olhar o status. Em 27/11 o TibiaData estava instável, então todo char virava "não encontrado". O usuário conseguiu adicionar o Pepiter em 28/11.
- [x] Site (fix69): mensagem nova pra `tibia_unavailable`, "não encontrado" pede pra conferir nome exato, e o "código não encontrado" avisa que o TibiaData demora alguns minutos pra atualizar.
- [x] Edge function `character-verify` v2 publicada 01/12 com ok da Kemay: tenta TibiaData oficial e depois o worker; só diz "não encontrado" se a API responder 404; senão devolve `tibia_unavailable` (503). Também normaliza espaços duplos no nome.
