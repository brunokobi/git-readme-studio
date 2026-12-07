import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import type { ContactKind, ExportFormat } from "./types";

/** Studio languages. Portuguese (Brazil) is the default; the choice is kept in ?lang= and localStorage. */
export const LANGS = [
  { id: "pt", html: "pt-BR", label: "Português (BR)" },
  { id: "en", html: "en", label: "English" },
  { id: "hi", html: "hi", label: "हिन्दी" },
  { id: "zh", html: "zh-CN", label: "中文" },
  { id: "ja", html: "ja", label: "日本語" },
  { id: "de", html: "de", label: "Deutsch" },
] as const;

export type Lang = (typeof LANGS)[number]["id"];
export const DEFAULT_LANG: Lang = "pt";

type ContactText = Record<ContactKind, { label: string; placeholder: string }>;

export interface Messages {
  tagline: string;
  language: string;
  userLabel: string;
  loadProfile: string;
  invalidUser: string;
  thumbAlt: (name: string) => string;
  themesHeading: string;
  mode: string;
  dark: string;
  light: string;
  darkOnly: string;
  layout: string;
  compact: string;
  full: string;
  extras: string;
  gameLabel: (game?: string) => string;
  gameHint: string;
  madeWithLabel: string;
  madeWithHint: string;
  stackLabel: string;
  stackOptional: string;
  stackHint: string;
  stackClear: string;
  stackCategories: Record<string, string>;
  achievementsLabel: string;
  achievementsHint: string;
  newsLabel: string;
  newsHint: string;
  top: (n: number) => string;
  contacts: string;
  contactsOptional: string;
  contactsHint: string;
  phoneNote: string;
  contactsHeading: string;
  levelsHeading: string;
  contactText: ContactText;
  titleLabel: string;
  titlePlaceholder: string;
  hideLabel: string;
  hideLabels: Record<string, string>;
  preview: {
    card: string;
    game: string;
    news: string;
    stack: string;
    achievements: string;
    sample: (what: string) => string;
    ofUser: (what: string, user: string) => string;
    live: (what: string) => string;
    sampleAlt: (what: string) => string;
    generating: string;
    serverError: string;
  };
  exporter: { copy: string; copied: string; needUser: string; readmeTab: string; hints: Record<ExportFormat, string> };
  radar: { title: string; alt: string; before: string; strong: string; after: string };
  footer: { privacy: string; sponsor: string; code: string; portfolio: string; rights: string };
  snippet: {
    statsAlt: (user: string) => string;
    gameAlt: (user: string) => string;
    newsAlt: string;
    noSecret: string;
    useInReadme: string;
    liveImages: string;
    /** text of the "made with" badge appended to the snippets (left part of the badge) */
    madeWith: string;
    stackAlt: string;
    achievementsAlt: (user: string) => string;
    readme: {
      hello: (user: string) => string;
      intro: string;
      sections: { stats: string; game: string; stack: string; achievements: string; news: string; contacts: string };
    };
  };
}

const pt: Messages = {
  tagline: "Cards SVG com temas para o seu perfil do GitHub · grátis, sem login",
  language: "Idioma",
  userLabel: "Usuário do GitHub",
  loadProfile: "Carregar perfil",
  invalidUser: "Use um usuário válido do GitHub, por exemplo octocat.",
  thumbAlt: (name) => `Miniatura do tema ${name}`,
  themesHeading: "Temas",
  mode: "Modo",
  dark: "Escuro",
  light: "Claro",
  darkOnly: "Este tema tem só a versão escura.",
  layout: "Layout",
  compact: "Compacto",
  full: "Completo (top 10)",
  extras: "Extras",
  gameLabel: (game) => `Incluir minijogo${game ? `: ${game}` : ""}`,
  gameHint: "Um joguinho animado em cima do seu calendário de contribuições. Cada tema tem o seu: cobrinha, corrida, quebra-blocos, campo minado…",
  madeWithLabel: "Incluir selo “feito com”",
  madeWithHint: "Um selo pequeno no fim do código, no estilo do tema, que leva quem visita o seu perfil até este estúdio.",
  stackLabel: "Stack",
  stackOptional: "(opcional, até 30)",
  stackHint: "Clique nas tecnologias que você usa: elas viram um card no estilo do tema.",
  stackClear: "Limpar",
  stackCategories: {
    lang: "Linguagens",
    front: "Frontend e mobile",
    back: "Backend",
    data: "Bancos de dados",
    cloud: "Nuvem e DevOps",
    ai: "Dados e IA",
    tools: "Ferramentas",
  },
  achievementsLabel: "Incluir conquistas",
  achievementsHint: "Oito medalhas de bronze, prata e ouro calculadas a partir dos seus números públicos no GitHub: sequência, estrelas, commits, seguidores…",
  newsLabel: "Incluir notícias de IA",
  newsHint: "As notícias de IA mais importantes do momento, no estilo do tema. Vêm de brunokobi.tech/news e se atualizam sozinhas a cada 30 min.",
  top: (n) => `Top ${n}`,
  contacts: "Contatos e redes",
  contactsOptional: "(opcional, no estilo do tema)",
  contactsHint: "Cada contato vira um badge clicável abaixo do card. Só aparece o que você preencher.",
  phoneNote: "No GitHub, o link de telefone (tel:) não fica clicável; o número aparece no badge. Prefira o WhatsApp.",
  contactsHeading: "Contatos",
  levelsHeading: "Como o nível muda neste tema",
  contactText: {
    linkedin: { label: "LinkedIn", placeholder: "seu-usuario ou URL do perfil" },
    instagram: { label: "Instagram", placeholder: "@usuario" },
    x: { label: "X (Twitter)", placeholder: "@usuario" },
    youtube: { label: "YouTube", placeholder: "@canal" },
    portfolio: { label: "Portfólio / site", placeholder: "meusite.dev" },
    whatsapp: { label: "WhatsApp", placeholder: "+55 27 99999-0000" },
    phone: { label: "Telefone", placeholder: "+55 27 3333-0000" },
    email: { label: "E-mail", placeholder: "voce@email.com" },
    telegram: { label: "Telegram", placeholder: "@usuario" },
  },
  titleLabel: "Título ou assinatura",
  titlePlaceholder: "ex.: BK",
  hideLabel: "Ocultar",
  hideLabels: {
    commits: "Commits", prs: "Pull requests", issues: "Issues", stars: "Estrelas", forks: "Forks",
    repos: "Repositórios", followers: "Seguidores", streak: "Streak", age: "Idade da conta",
    languages: "Linguagens", top_repos: "Top repositórios", avatar: "Avatar", activity: "Mapa de atividade",
  },
  preview: {
    card: "Card",
    game: "Minijogo",
    news: "Notícias de IA",
    stack: "Stack",
    achievements: "Conquistas",
    sample: (w) => `${w} com um perfil de exemplo`,
    ofUser: (w, u) => `${w} de @${u}`,
    live: (w) => `${w}, ao vivo`,
    sampleAlt: (w) => `${w} de exemplo`,
    generating: "gerando…",
    serverError: "Não foi possível falar com o servidor. Tente de novo em instantes.",
  },
  exporter: {
    copy: "Copiar",
    copied: "Copiado!",
    needUser: "Carregue um usuário do GitHub para gerar o código.",
    readmeTab: "README pronto",
    hints: {
      markdown: "Cole no README.md do repositório do seu perfil (usuario/usuario). Atualiza sozinho.",
      html: "Mesmo card, centralizado. Também vai no README.md.",
      actions: "Sem depender deste servidor: o GitHub gera o SVG uma vez por dia no seu repositório. Não precisa de token.",
      readme: "Um README.md completo, com saudação e seções, para colar de uma vez no repositório do seu perfil (usuario/usuario).",
    },
  },
  radar: {
    title: "Radar de visitante",
    alt: "Sua localização aproximada, estimada pelo IP",
    before: "Este badge mostra a sua cidade aproximada: no momento em que a imagem carrega, o servidor consulta o seu IP num serviço de geolocalização e não guarda o IP. Ele ",
    strong: "não funciona dentro de um README",
    after: ": o GitHub busca as imagens pelo proxy dele (camo), então o servidor só enxergaria o IP do GitHub, nunca o de quem visita o perfil.",
  },
  footer: {
    privacy: "Só dados públicos do GitHub · cache de algumas horas · nenhum login, cookie ou rastreamento.",
    sponsor: "Apoie no GitHub Sponsors",
    code: "Código no GitHub",
    portfolio: "Portfólio brunokobi.tech",
    rights: "© 2026 Bruno Kobi. Todos os direitos reservados.",
  },
  snippet: {
    statsAlt: (u) => `GitHub stats de @${u}`,
    gameAlt: (u) => `Minijogo de contribuições de @${u}`,
    newsAlt: "Top notícias de IA",
    noSecret: "Não precisa de nenhum segredo: usa o token automático do GitHub.",
    useInReadme: "No README.md use:",
    liveImages: "Imagens ao vivo (cole também no README.md):",
    madeWith: "feito com",
    stackAlt: "Minha stack",
    achievementsAlt: (u) => `Conquistas de @${u}`,
    readme: {
      hello: (u) => `Olá, eu sou @${u} 👋`,
      intro: "Bem-vindo ao meu perfil do GitHub!",
      sections: {
        stats: "📊 Estatísticas",
        game: "🎮 Minijogo",
        stack: "🧰 Stack",
        achievements: "🏆 Conquistas",
        news: "📰 Notícias de IA",
        contacts: "📫 Contato",
      },
    },
  },
};

const en: Messages = {
  tagline: "Themed SVG cards for your GitHub profile · free, no login",
  language: "Language",
  userLabel: "GitHub username",
  loadProfile: "Load profile",
  invalidUser: "Use a valid GitHub username, for example octocat.",
  thumbAlt: (name) => `${name} theme thumbnail`,
  themesHeading: "Themes",
  mode: "Mode",
  dark: "Dark",
  light: "Light",
  darkOnly: "This theme only has a dark version.",
  layout: "Layout",
  compact: "Compact",
  full: "Full (top 10)",
  extras: "Extras",
  gameLabel: (game) => `Include mini-game${game ? `: ${game}` : ""}`,
  gameHint: "A small animated game on top of your contribution calendar. Each theme has its own: snake, racing, breakout, minesweeper…",
  madeWithLabel: "Include “made with” badge",
  madeWithHint: "A small badge at the end of the code, in the theme's style, that takes visitors of your profile to this studio.",
  stackLabel: "Stack",
  stackOptional: "(optional, up to 30)",
  stackHint: "Click the technologies you use: they become a card in the theme's style.",
  stackClear: "Clear",
  stackCategories: {
    lang: "Languages",
    front: "Frontend & mobile",
    back: "Backend",
    data: "Databases",
    cloud: "Cloud & DevOps",
    ai: "Data & AI",
    tools: "Tools",
  },
  achievementsLabel: "Include achievements",
  achievementsHint: "Eight bronze, silver and gold medals worked out from your public GitHub numbers: streak, stars, commits, followers…",
  newsLabel: "Include AI news",
  newsHint: "The most important AI news right now, in the theme's style. They come from brunokobi.tech/news and refresh every 30 min.",
  top: (n) => `Top ${n}`,
  contacts: "Contacts & socials",
  contactsOptional: "(optional, in the theme's style)",
  contactsHint: "Each contact becomes a clickable badge below the card. Only what you fill in shows up.",
  phoneNote: "On GitHub, phone links (tel:) are not clickable; the number is shown on the badge. Prefer WhatsApp.",
  contactsHeading: "Contacts",
  levelsHeading: "How the level changes in this theme",
  contactText: {
    linkedin: { label: "LinkedIn", placeholder: "your-username or profile URL" },
    instagram: { label: "Instagram", placeholder: "@username" },
    x: { label: "X (Twitter)", placeholder: "@username" },
    youtube: { label: "YouTube", placeholder: "@channel" },
    portfolio: { label: "Portfolio / website", placeholder: "mysite.dev" },
    whatsapp: { label: "WhatsApp", placeholder: "+1 555 010 0000" },
    phone: { label: "Phone", placeholder: "+1 555 010 0000" },
    email: { label: "E-mail", placeholder: "you@email.com" },
    telegram: { label: "Telegram", placeholder: "@username" },
  },
  titleLabel: "Title or signature",
  titlePlaceholder: "e.g. BK",
  hideLabel: "Hide",
  hideLabels: {
    commits: "Commits", prs: "Pull requests", issues: "Issues", stars: "Stars", forks: "Forks",
    repos: "Repositories", followers: "Followers", streak: "Streak", age: "Account age",
    languages: "Languages", top_repos: "Top repositories", avatar: "Avatar", activity: "Activity map",
  },
  preview: {
    card: "Card",
    game: "Mini-game",
    news: "AI news",
    stack: "Stack",
    achievements: "Achievements",
    sample: (w) => `${w} with a sample profile`,
    ofUser: (w, u) => `${w} for @${u}`,
    live: (w) => `${w}, live`,
    sampleAlt: (w) => `Sample ${w.toLowerCase()}`,
    generating: "rendering…",
    serverError: "Could not reach the server. Please try again in a moment.",
  },
  exporter: {
    copy: "Copy",
    copied: "Copied!",
    needUser: "Load a GitHub username to generate the code.",
    readmeTab: "Full README",
    hints: {
      markdown: "Paste it into the README.md of your profile repository (username/username). It updates by itself.",
      html: "Same card, centered. It also goes into README.md.",
      actions: "No dependency on this server: GitHub renders the SVG once a day in your repository. No token needed.",
      readme: "A complete README.md, with a greeting and sections, to paste at once into your profile repository (username/username).",
    },
  },
  radar: {
    title: "Visitor radar",
    alt: "Your approximate location, estimated from your IP",
    before: "This badge shows your approximate city: when the image loads, the server looks up your IP in a geolocation service and does not store it. It ",
    strong: "does not work inside a README",
    after: ": GitHub fetches images through its own proxy (camo), so the server would only see GitHub's IP, never the visitor's.",
  },
  footer: {
    privacy: "Public GitHub data only · cached for a few hours · no login, cookies or tracking.",
    sponsor: "Support on GitHub Sponsors",
    code: "Code on GitHub",
    portfolio: "Portfolio brunokobi.tech",
    rights: "© 2026 Bruno Kobi. All rights reserved.",
  },
  snippet: {
    statsAlt: (u) => `GitHub stats for @${u}`,
    gameAlt: (u) => `Contribution mini-game for @${u}`,
    newsAlt: "Top AI news",
    noSecret: "No secret needed: it uses GitHub's automatic token.",
    useInReadme: "In README.md use:",
    liveImages: "Live images (paste them into README.md too):",
    madeWith: "made with",
    stackAlt: "My stack",
    achievementsAlt: (u) => `Achievements of @${u}`,
    readme: {
      hello: (u) => `Hi, I'm @${u} 👋`,
      intro: "Welcome to my GitHub profile!",
      sections: {
        stats: "📊 Stats",
        game: "🎮 Mini-game",
        stack: "🧰 Stack",
        achievements: "🏆 Achievements",
        news: "📰 AI news",
        contacts: "📫 Contact",
      },
    },
  },
};

const hi: Messages = {
  tagline: "आपकी GitHub प्रोफ़ाइल के लिए थीम वाले SVG कार्ड · मुफ़्त, बिना लॉगिन",
  language: "भाषा",
  userLabel: "GitHub यूज़रनेम",
  loadProfile: "प्रोफ़ाइल लोड करें",
  invalidUser: "कोई मान्य GitHub यूज़रनेम डालें, जैसे octocat।",
  thumbAlt: (name) => `${name} थीम का थंबनेल`,
  themesHeading: "थीम",
  mode: "मोड",
  dark: "डार्क",
  light: "लाइट",
  darkOnly: "इस थीम में सिर्फ़ डार्क वर्ज़न है।",
  layout: "लेआउट",
  compact: "कॉम्पैक्ट",
  full: "पूरा (टॉप 10)",
  extras: "अतिरिक्त",
  gameLabel: (game) => `मिनी-गेम जोड़ें${game ? `: ${game}` : ""}`,
  gameHint: "आपके कंट्रीब्यूशन कैलेंडर पर एक छोटा एनिमेटेड गेम। हर थीम का अपना गेम है: स्नेक, रेसिंग, ब्रेकआउट, माइनस्वीपर…",
  madeWithLabel: "“इससे बनाया गया” बैज जोड़ें",
  madeWithHint: "कोड के अंत में थीम की शैली में एक छोटा बैज, जो आपकी प्रोफ़ाइल देखने वालों को इस स्टूडियो तक ले जाता है।",
  stackLabel: "स्टैक",
  stackOptional: "(वैकल्पिक, 30 तक)",
  stackHint: "जिन तकनीकों का आप इस्तेमाल करते हैं उन पर क्लिक करें: वे थीम की शैली में एक कार्ड बन जाती हैं।",
  stackClear: "साफ़ करें",
  stackCategories: {
    lang: "भाषाएँ",
    front: "फ्रंटएंड और मोबाइल",
    back: "बैकएंड",
    data: "डेटाबेस",
    cloud: "क्लाउड और DevOps",
    ai: "डेटा और AI",
    tools: "टूल",
  },
  achievementsLabel: "उपलब्धियाँ जोड़ें",
  achievementsHint: "आपके सार्वजनिक GitHub आँकड़ों से बने कांस्य, रजत और स्वर्ण के आठ पदक: स्ट्रीक, स्टार, कमिट, फ़ॉलोअर…",
  newsLabel: "AI समाचार जोड़ें",
  newsHint: "इस समय की सबसे अहम AI ख़बरें, थीम की शैली में। ये brunokobi.tech/news से आती हैं और हर 30 मिनट में अपने-आप अपडेट होती हैं।",
  top: (n) => `टॉप ${n}`,
  contacts: "संपर्क और सोशल",
  contactsOptional: "(वैकल्पिक, थीम की शैली में)",
  contactsHint: "हर संपर्क कार्ड के नीचे एक क्लिक करने योग्य बैज बन जाता है। सिर्फ़ वही दिखता है जो आप भरते हैं।",
  phoneNote: "GitHub पर फ़ोन लिंक (tel:) क्लिक नहीं होते; नंबर बैज पर दिखता है। WhatsApp बेहतर है।",
  contactsHeading: "संपर्क",
  levelsHeading: "इस थीम में लेवल कैसे बदलता है",
  contactText: {
    linkedin: { label: "LinkedIn", placeholder: "आपका-यूज़रनेम या प्रोफ़ाइल URL" },
    instagram: { label: "Instagram", placeholder: "@यूज़रनेम" },
    x: { label: "X (Twitter)", placeholder: "@यूज़रनेम" },
    youtube: { label: "YouTube", placeholder: "@चैनल" },
    portfolio: { label: "पोर्टफ़ोलियो / वेबसाइट", placeholder: "mysite.dev" },
    whatsapp: { label: "WhatsApp", placeholder: "+91 98765 43210" },
    phone: { label: "फ़ोन", placeholder: "+91 98765 43210" },
    email: { label: "ई-मेल", placeholder: "aap@email.com" },
    telegram: { label: "Telegram", placeholder: "@यूज़रनेम" },
  },
  titleLabel: "शीर्षक या हस्ताक्षर",
  titlePlaceholder: "जैसे: BK",
  hideLabel: "छिपाएँ",
  hideLabels: {
    commits: "कमिट", prs: "पुल रिक्वेस्ट", issues: "इश्यू", stars: "स्टार", forks: "फ़ोर्क",
    repos: "रिपॉज़िटरी", followers: "फ़ॉलोअर", streak: "स्ट्रीक", age: "अकाउंट की उम्र",
    languages: "भाषाएँ", top_repos: "टॉप रिपॉज़िटरी", avatar: "अवतार", activity: "गतिविधि मैप",
  },
  preview: {
    card: "कार्ड",
    game: "मिनी-गेम",
    news: "AI समाचार",
    stack: "स्टैक",
    achievements: "उपलब्धियाँ",
    sample: (w) => `उदाहरण प्रोफ़ाइल के साथ ${w}`,
    ofUser: (w, u) => `@${u} का ${w}`,
    live: (w) => `${w}, लाइव`,
    sampleAlt: (w) => `उदाहरण ${w}`,
    generating: "बन रहा है…",
    serverError: "सर्वर से संपर्क नहीं हो सका। थोड़ी देर में फिर कोशिश करें।",
  },
  exporter: {
    copy: "कॉपी करें",
    copied: "कॉपी हो गया!",
    needUser: "कोड बनाने के लिए कोई GitHub यूज़रनेम लोड करें।",
    readmeTab: "पूरा README",
    hints: {
      markdown: "इसे अपनी प्रोफ़ाइल रिपॉज़िटरी (username/username) की README.md में पेस्ट करें। यह अपने-आप अपडेट होता है।",
      html: "वही कार्ड, बीच में। यह भी README.md में जाता है।",
      actions: "इस सर्वर पर निर्भर नहीं: GitHub आपकी रिपॉज़िटरी में दिन में एक बार SVG बनाता है। टोकन की ज़रूरत नहीं।",
      readme: "अभिवादन और सेक्शन के साथ एक पूरा README.md, जिसे एक बार में अपनी प्रोफ़ाइल रिपॉज़िटरी (username/username) में पेस्ट करें।",
    },
  },
  radar: {
    title: "विज़िटर रडार",
    alt: "आपकी अनुमानित लोकेशन, IP से अनुमानित",
    before: "यह बैज आपका अनुमानित शहर दिखाता है: इमेज लोड होते समय सर्वर आपके IP को एक जियोलोकेशन सेवा में देखता है और IP को सेव नहीं करता। यह ",
    strong: "README के अंदर काम नहीं करता",
    after: ": GitHub इमेज अपने प्रॉक्सी (camo) से लाता है, इसलिए सर्वर को सिर्फ़ GitHub का IP दिखेगा, विज़िटर का नहीं।",
  },
  footer: {
    privacy: "सिर्फ़ सार्वजनिक GitHub डेटा · कुछ घंटों का कैश · कोई लॉगिन, कुकी या ट्रैकिंग नहीं।",
    sponsor: "GitHub Sponsors पर सहयोग करें",
    code: "GitHub पर कोड",
    portfolio: "पोर्टफ़ोलियो brunokobi.tech",
    rights: "© 2026 Bruno Kobi. सर्वाधिकार सुरक्षित।",
  },
  snippet: {
    statsAlt: (u) => `@${u} के GitHub आँकड़े`,
    gameAlt: (u) => `@${u} का कंट्रीब्यूशन मिनी-गेम`,
    newsAlt: "टॉप AI समाचार",
    noSecret: "किसी सीक्रेट की ज़रूरत नहीं: यह GitHub का ऑटोमैटिक टोकन इस्तेमाल करता है।",
    useInReadme: "README.md में लिखें:",
    liveImages: "लाइव इमेज (इन्हें भी README.md में पेस्ट करें):",
    madeWith: "इससे बनाया गया",
    stackAlt: "मेरा स्टैक",
    achievementsAlt: (u) => `@${u} की उपलब्धियाँ`,
    readme: {
      hello: (u) => `नमस्ते, मैं @${u} हूँ 👋`,
      intro: "मेरी GitHub प्रोफ़ाइल पर आपका स्वागत है!",
      sections: {
        stats: "📊 आँकड़े",
        game: "🎮 मिनी-गेम",
        stack: "🧰 स्टैक",
        achievements: "🏆 उपलब्धियाँ",
        news: "📰 AI समाचार",
        contacts: "📫 संपर्क",
      },
    },
  },
};

const zh: Messages = {
  tagline: "为你的 GitHub 主页生成主题 SVG 卡片 · 免费，无需登录",
  language: "语言",
  userLabel: "GitHub 用户名",
  loadProfile: "加载资料",
  invalidUser: "请输入有效的 GitHub 用户名，例如 octocat。",
  thumbAlt: (name) => `${name} 主题缩略图`,
  themesHeading: "主题",
  mode: "模式",
  dark: "深色",
  light: "浅色",
  darkOnly: "此主题只有深色版本。",
  layout: "布局",
  compact: "紧凑",
  full: "完整（前 10）",
  extras: "附加",
  gameLabel: (game) => `包含小游戏${game ? `：${game}` : ""}`,
  gameHint: "在你的贡献日历上运行的小动画游戏。每个主题都有自己的游戏：贪吃蛇、赛车、打砖块、扫雷……",
  madeWithLabel: "包含“制作工具”徽章",
  madeWithHint: "代码末尾的一个主题风格小徽章，把访问你主页的人带到这个工作室。",
  stackLabel: "技术栈",
  stackOptional: "（可选，最多 30 项）",
  stackHint: "点击你使用的技术：它们会变成一张主题风格的卡片。",
  stackClear: "清空",
  stackCategories: {
    lang: "编程语言",
    front: "前端与移动端",
    back: "后端",
    data: "数据库",
    cloud: "云与 DevOps",
    ai: "数据与 AI",
    tools: "工具",
  },
  achievementsLabel: "包含成就",
  achievementsHint: "根据你在 GitHub 上的公开数据计算出的八枚铜、银、金奖章：连续天数、星标、提交、关注者……",
  newsLabel: "包含 AI 新闻",
  newsHint: "当前最重要的 AI 新闻，采用主题风格。来自 brunokobi.tech/news，每 30 分钟自动更新。",
  top: (n) => `前 ${n}`,
  contacts: "联系方式与社交",
  contactsOptional: "（可选，采用主题风格）",
  contactsHint: "每个联系方式都会在卡片下方生成一个可点击的徽章。只显示你填写的内容。",
  phoneNote: "在 GitHub 上，电话链接（tel:）无法点击；号码会显示在徽章上。建议使用 WhatsApp。",
  contactsHeading: "联系方式",
  levelsHeading: "此主题的等级如何变化",
  contactText: {
    linkedin: { label: "LinkedIn", placeholder: "用户名或个人主页 URL" },
    instagram: { label: "Instagram", placeholder: "@用户名" },
    x: { label: "X (Twitter)", placeholder: "@用户名" },
    youtube: { label: "YouTube", placeholder: "@频道" },
    portfolio: { label: "作品集 / 网站", placeholder: "mysite.dev" },
    whatsapp: { label: "WhatsApp", placeholder: "+86 138 0000 0000" },
    phone: { label: "电话", placeholder: "+86 138 0000 0000" },
    email: { label: "电子邮件", placeholder: "you@email.com" },
    telegram: { label: "Telegram", placeholder: "@用户名" },
  },
  titleLabel: "标题或签名",
  titlePlaceholder: "例如：BK",
  hideLabel: "隐藏",
  hideLabels: {
    commits: "提交", prs: "拉取请求", issues: "议题", stars: "星标", forks: "复刻",
    repos: "仓库", followers: "关注者", streak: "连续天数", age: "账号年龄",
    languages: "语言", top_repos: "热门仓库", avatar: "头像", activity: "活动图",
  },
  preview: {
    card: "卡片",
    game: "小游戏",
    news: "AI 新闻",
    stack: "技术栈",
    achievements: "成就",
    sample: (w) => `${w}（示例资料）`,
    ofUser: (w, u) => `@${u} 的${w}`,
    live: (w) => `${w} · 实时`,
    sampleAlt: (w) => `示例${w}`,
    generating: "生成中……",
    serverError: "无法连接服务器，请稍后再试。",
  },
  exporter: {
    copy: "复制",
    copied: "已复制！",
    needUser: "加载一个 GitHub 用户名以生成代码。",
    readmeTab: "完整 README",
    hints: {
      markdown: "粘贴到你主页仓库（用户名/用户名）的 README.md 中，会自动更新。",
      html: "同一张卡片，居中显示。同样放在 README.md 中。",
      actions: "不依赖本服务器：GitHub 每天在你的仓库中生成一次 SVG。无需令牌。",
      readme: "一份完整的 README.md，带问候语和各个部分，一次性粘贴到你的主页仓库（用户名/用户名）。",
    },
  },
  radar: {
    title: "访客雷达",
    alt: "根据 IP 估算的你的大致位置",
    before: "此徽章显示你的大致城市：图片加载时，服务器会在地理定位服务中查询你的 IP，且不会保存 IP。它",
    strong: "在 README 中无法使用",
    after: "：GitHub 通过自己的代理（camo）获取图片，因此服务器只能看到 GitHub 的 IP，看不到访客的 IP。",
  },
  footer: {
    privacy: "仅使用公开的 GitHub 数据 · 缓存数小时 · 无登录、无 Cookie、无跟踪。",
    sponsor: "在 GitHub Sponsors 上支持",
    code: "GitHub 上的代码",
    portfolio: "作品集 brunokobi.tech",
    rights: "© 2026 Bruno Kobi. 保留所有权利。",
  },
  snippet: {
    statsAlt: (u) => `@${u} 的 GitHub 统计`,
    gameAlt: (u) => `@${u} 的贡献小游戏`,
    newsAlt: "热门 AI 新闻",
    noSecret: "无需任何密钥：使用 GitHub 的自动令牌。",
    useInReadme: "在 README.md 中使用：",
    liveImages: "实时图片（也粘贴到 README.md 中）：",
    madeWith: "制作工具",
    stackAlt: "我的技术栈",
    achievementsAlt: (u) => `@${u} 的成就`,
    readme: {
      hello: (u) => `你好，我是 @${u} 👋`,
      intro: "欢迎来到我的 GitHub 主页！",
      sections: {
        stats: "📊 统计",
        game: "🎮 小游戏",
        stack: "🧰 技术栈",
        achievements: "🏆 成就",
        news: "📰 AI 新闻",
        contacts: "📫 联系方式",
      },
    },
  },
};

const ja: Messages = {
  tagline: "GitHub プロフィール用のテーマ付き SVG カード · 無料・ログイン不要",
  language: "言語",
  userLabel: "GitHub ユーザー名",
  loadProfile: "プロフィールを読み込む",
  invalidUser: "有効な GitHub ユーザー名を入力してください（例: octocat）。",
  thumbAlt: (name) => `${name} テーマのサムネイル`,
  themesHeading: "テーマ",
  mode: "モード",
  dark: "ダーク",
  light: "ライト",
  darkOnly: "このテーマはダーク版のみです。",
  layout: "レイアウト",
  compact: "コンパクト",
  full: "フル（トップ 10）",
  extras: "オプション",
  gameLabel: (game) => `ミニゲームを追加${game ? `: ${game}` : ""}`,
  gameHint: "コントリビューションカレンダーの上で動く小さなアニメーションゲーム。テーマごとに違います: スネーク、レース、ブロック崩し、マインスイーパー…",
  madeWithLabel: "「作成ツール」バッジを追加",
  madeWithHint: "コードの最後に入るテーマ風の小さなバッジ。プロフィールを見た人をこのスタジオへ案内します。",
  stackLabel: "技術スタック",
  stackOptional: "（任意・最大 30）",
  stackHint: "使っている技術をクリック: テーマのスタイルのカードになります。",
  stackClear: "クリア",
  stackCategories: {
    lang: "言語",
    front: "フロントエンド・モバイル",
    back: "バックエンド",
    data: "データベース",
    cloud: "クラウド・DevOps",
    ai: "データ・AI",
    tools: "ツール",
  },
  achievementsLabel: "実績を追加",
  achievementsHint: "GitHub の公開データから計算する、ブロンズ・シルバー・ゴールドの 8 つのメダル: 連続記録、スター、コミット、フォロワー…",
  newsLabel: "AI ニュースを追加",
  newsHint: "今いちばん重要な AI ニュースをテーマのスタイルで表示。brunokobi.tech/news から取得し、30 分ごとに自動更新されます。",
  top: (n) => `トップ ${n}`,
  contacts: "連絡先と SNS",
  contactsOptional: "（任意・テーマのスタイル）",
  contactsHint: "各連絡先はカードの下にクリックできるバッジになります。入力したものだけが表示されます。",
  phoneNote: "GitHub では電話リンク（tel:）はクリックできません。番号はバッジに表示されます。WhatsApp がおすすめです。",
  contactsHeading: "連絡先",
  levelsHeading: "このテーマのレベルの決まり方",
  contactText: {
    linkedin: { label: "LinkedIn", placeholder: "ユーザー名またはプロフィール URL" },
    instagram: { label: "Instagram", placeholder: "@ユーザー名" },
    x: { label: "X (Twitter)", placeholder: "@ユーザー名" },
    youtube: { label: "YouTube", placeholder: "@チャンネル" },
    portfolio: { label: "ポートフォリオ / サイト", placeholder: "mysite.dev" },
    whatsapp: { label: "WhatsApp", placeholder: "+81 90 1234 5678" },
    phone: { label: "電話", placeholder: "+81 90 1234 5678" },
    email: { label: "メール", placeholder: "you@email.com" },
    telegram: { label: "Telegram", placeholder: "@ユーザー名" },
  },
  titleLabel: "タイトルまたはサイン",
  titlePlaceholder: "例: BK",
  hideLabel: "非表示",
  hideLabels: {
    commits: "コミット", prs: "プルリクエスト", issues: "Issue", stars: "スター", forks: "フォーク",
    repos: "リポジトリ", followers: "フォロワー", streak: "連続記録", age: "アカウント歴",
    languages: "言語", top_repos: "トップリポジトリ", avatar: "アバター", activity: "アクティビティマップ",
  },
  preview: {
    card: "カード",
    game: "ミニゲーム",
    news: "AI ニュース",
    stack: "技術スタック",
    achievements: "実績",
    sample: (w) => `${w}（サンプルプロフィール）`,
    ofUser: (w, u) => `@${u} の${w}`,
    live: (w) => `${w}・ライブ`,
    sampleAlt: (w) => `サンプルの${w}`,
    generating: "生成中…",
    serverError: "サーバーに接続できませんでした。しばらくしてからもう一度お試しください。",
  },
  exporter: {
    copy: "コピー",
    copied: "コピーしました！",
    needUser: "コードを生成するには GitHub ユーザー名を読み込んでください。",
    readmeTab: "完成版 README",
    hints: {
      markdown: "プロフィール用リポジトリ（ユーザー名/ユーザー名）の README.md に貼り付けてください。自動で更新されます。",
      html: "同じカードを中央寄せで表示。これも README.md に入れます。",
      actions: "このサーバーに依存しません: GitHub があなたのリポジトリで 1 日 1 回 SVG を生成します。トークン不要。",
      readme: "あいさつとセクション入りの README.md 一式。プロフィール用リポジトリ（ユーザー名/ユーザー名）にそのまま貼り付けます。",
    },
  },
  radar: {
    title: "訪問者レーダー",
    alt: "IP から推定したおおよその現在地",
    before: "このバッジはおおよその都市を表示します: 画像の読み込み時に、サーバーが位置情報サービスで IP を調べます。IP は保存しません。これは",
    strong: "README の中では動きません",
    after: ": GitHub は自前のプロキシ（camo）経由で画像を取得するため、サーバーには GitHub の IP しか見えず、訪問者の IP は見えません。",
  },
  footer: {
    privacy: "GitHub の公開データのみ · 数時間キャッシュ · ログイン・Cookie・トラッキングなし。",
    sponsor: "GitHub Sponsors で支援する",
    code: "GitHub のコード",
    portfolio: "ポートフォリオ brunokobi.tech",
    rights: "© 2026 Bruno Kobi. All rights reserved.",
  },
  snippet: {
    statsAlt: (u) => `@${u} の GitHub 統計`,
    gameAlt: (u) => `@${u} のコントリビューションミニゲーム`,
    newsAlt: "トップ AI ニュース",
    noSecret: "シークレットは不要: GitHub の自動トークンを使います。",
    useInReadme: "README.md ではこう書きます:",
    liveImages: "ライブ画像（これも README.md に貼り付け）:",
    madeWith: "作成ツール",
    stackAlt: "技術スタック",
    achievementsAlt: (u) => `@${u} の実績`,
    readme: {
      hello: (u) => `こんにちは、@${u} です 👋`,
      intro: "私の GitHub プロフィールへようこそ！",
      sections: {
        stats: "📊 統計",
        game: "🎮 ミニゲーム",
        stack: "🧰 技術スタック",
        achievements: "🏆 実績",
        news: "📰 AI ニュース",
        contacts: "📫 連絡先",
      },
    },
  },
};

const de: Messages = {
  tagline: "SVG-Karten mit Themes für dein GitHub-Profil · kostenlos, ohne Login",
  language: "Sprache",
  userLabel: "GitHub-Benutzername",
  loadProfile: "Profil laden",
  invalidUser: "Gib einen gültigen GitHub-Benutzernamen ein, zum Beispiel octocat.",
  thumbAlt: (name) => `Vorschau des Themes ${name}`,
  themesHeading: "Themes",
  mode: "Modus",
  dark: "Dunkel",
  light: "Hell",
  darkOnly: "Dieses Theme gibt es nur in Dunkel.",
  layout: "Layout",
  compact: "Kompakt",
  full: "Vollständig (Top 10)",
  extras: "Extras",
  gameLabel: (game) => `Minispiel einbinden${game ? `: ${game}` : ""}`,
  gameHint: "Ein kleines animiertes Spiel auf deinem Beitragskalender. Jedes Theme hat sein eigenes: Snake, Rennen, Breakout, Minesweeper…",
  madeWithLabel: "„erstellt mit“-Badge einbinden",
  madeWithHint: "Ein kleines Badge am Ende des Codes im Stil des Themes, das Besucher deines Profils zu diesem Studio führt.",
  stackLabel: "Stack",
  stackOptional: "(optional, bis zu 30)",
  stackHint: "Klick auf die Technologien, die du nutzt: Sie werden zu einer Karte im Stil des Themes.",
  stackClear: "Leeren",
  stackCategories: {
    lang: "Sprachen",
    front: "Frontend & Mobile",
    back: "Backend",
    data: "Datenbanken",
    cloud: "Cloud & DevOps",
    ai: "Daten & KI",
    tools: "Werkzeuge",
  },
  achievementsLabel: "Erfolge einbinden",
  achievementsHint: "Acht Medaillen in Bronze, Silber und Gold, berechnet aus deinen öffentlichen GitHub-Zahlen: Streak, Sterne, Commits, Follower…",
  newsLabel: "KI-News einbinden",
  newsHint: "Die wichtigsten KI-News im Moment, im Stil des Themes. Sie kommen von brunokobi.tech/news und aktualisieren sich alle 30 Minuten.",
  top: (n) => `Top ${n}`,
  contacts: "Kontakte & Social Media",
  contactsOptional: "(optional, im Stil des Themes)",
  contactsHint: "Jeder Kontakt wird zu einem klickbaren Badge unter der Karte. Es erscheint nur, was du ausfüllst.",
  phoneNote: "Auf GitHub sind Telefonlinks (tel:) nicht klickbar; die Nummer steht auf dem Badge. Nimm lieber WhatsApp.",
  contactsHeading: "Kontakte",
  levelsHeading: "So ändert sich die Stufe in diesem Theme",
  contactText: {
    linkedin: { label: "LinkedIn", placeholder: "dein-name oder Profil-URL" },
    instagram: { label: "Instagram", placeholder: "@name" },
    x: { label: "X (Twitter)", placeholder: "@name" },
    youtube: { label: "YouTube", placeholder: "@kanal" },
    portfolio: { label: "Portfolio / Website", placeholder: "meineseite.dev" },
    whatsapp: { label: "WhatsApp", placeholder: "+49 151 23456789" },
    phone: { label: "Telefon", placeholder: "+49 30 1234567" },
    email: { label: "E-Mail", placeholder: "du@email.de" },
    telegram: { label: "Telegram", placeholder: "@name" },
  },
  titleLabel: "Titel oder Signatur",
  titlePlaceholder: "z. B. BK",
  hideLabel: "Ausblenden",
  hideLabels: {
    commits: "Commits", prs: "Pull Requests", issues: "Issues", stars: "Sterne", forks: "Forks",
    repos: "Repositories", followers: "Follower", streak: "Streak", age: "Kontoalter",
    languages: "Sprachen", top_repos: "Top-Repositories", avatar: "Avatar", activity: "Aktivitätskarte",
  },
  preview: {
    card: "Karte",
    game: "Minispiel",
    news: "KI-News",
    stack: "Stack",
    achievements: "Erfolge",
    sample: (w) => `${w} mit Beispielprofil`,
    ofUser: (w, u) => `${w} von @${u}`,
    live: (w) => `${w}, live`,
    sampleAlt: (w) => `${w} (Beispiel)`,
    generating: "wird erstellt…",
    serverError: "Der Server ist nicht erreichbar. Versuch es gleich noch einmal.",
  },
  exporter: {
    copy: "Kopieren",
    copied: "Kopiert!",
    needUser: "Lade einen GitHub-Benutzernamen, um den Code zu erzeugen.",
    readmeTab: "Fertige README",
    hints: {
      markdown: "In die README.md deines Profil-Repositorys (name/name) einfügen. Aktualisiert sich von selbst.",
      html: "Dieselbe Karte, zentriert. Kommt ebenfalls in die README.md.",
      actions: "Ohne diesen Server: GitHub erzeugt das SVG einmal am Tag in deinem Repository. Kein Token nötig.",
      readme: "Eine komplette README.md mit Begrüßung und Abschnitten, die du auf einmal in dein Profil-Repository (name/name) einfügst.",
    },
  },
  radar: {
    title: "Besucher-Radar",
    alt: "Dein ungefährer Standort, geschätzt anhand der IP",
    before: "Dieses Badge zeigt deine ungefähre Stadt: Beim Laden des Bildes fragt der Server deine IP bei einem Geolokalisierungsdienst ab und speichert sie nicht. Es ",
    strong: "funktioniert nicht in einer README",
    after: ": GitHub lädt Bilder über seinen eigenen Proxy (camo), daher sähe der Server nur die IP von GitHub, nie die des Besuchers.",
  },
  footer: {
    privacy: "Nur öffentliche GitHub-Daten · einige Stunden Cache · kein Login, keine Cookies, kein Tracking.",
    sponsor: "Über GitHub Sponsors unterstützen",
    code: "Code auf GitHub",
    portfolio: "Portfolio brunokobi.tech",
    rights: "© 2026 Bruno Kobi. Alle Rechte vorbehalten.",
  },
  snippet: {
    statsAlt: (u) => `GitHub-Statistiken von @${u}`,
    gameAlt: (u) => `Beitrags-Minispiel von @${u}`,
    newsAlt: "Top-KI-News",
    noSecret: "Kein Secret nötig: Es nutzt das automatische Token von GitHub.",
    useInReadme: "In der README.md verwenden:",
    liveImages: "Live-Bilder (ebenfalls in die README.md einfügen):",
    madeWith: "erstellt mit",
    stackAlt: "Mein Stack",
    achievementsAlt: (u) => `Erfolge von @${u}`,
    readme: {
      hello: (u) => `Hallo, ich bin @${u} 👋`,
      intro: "Willkommen auf meinem GitHub-Profil!",
      sections: {
        stats: "📊 Statistiken",
        game: "🎮 Minispiel",
        stack: "🧰 Stack",
        achievements: "🏆 Erfolge",
        news: "📰 KI-News",
        contacts: "📫 Kontakt",
      },
    },
  },
};

export const MESSAGES: Record<Lang, Messages> = { pt, en, hi, zh, ja, de };

export function isLang(value: unknown): value is Lang {
  return typeof value === "string" && LANGS.some((l) => l.id === value);
}

function initialLang(): Lang {
  const fromUrl = new URLSearchParams(window.location.search).get("lang");
  if (isLang(fromUrl)) return fromUrl;
  try {
    const saved = window.localStorage.getItem("studio-lang");
    if (isLang(saved)) return saved;
  } catch {
    // storage blocked: fall back to the default
  }
  return DEFAULT_LANG;
}

interface I18n {
  lang: Lang;
  t: Messages;
  setLang: (lang: Lang) => void;
}

const I18nContext = createContext<I18n>({ lang: DEFAULT_LANG, t: pt, setLang: () => undefined });

export function I18nProvider({ children }: { children: ReactNode }) {
  const [lang, setLang] = useState<Lang>(initialLang);

  useEffect(() => {
    document.documentElement.lang = LANGS.find((l) => l.id === lang)!.html;
    try {
      window.localStorage.setItem("studio-lang", lang);
    } catch {
      // ignore
    }
  }, [lang]);

  const value = useMemo(() => ({ lang, t: MESSAGES[lang], setLang }), [lang]);
  return <I18nContext.Provider value={value}>{children}</I18nContext.Provider>;
}

export function useI18n(): I18n {
  return useContext(I18nContext);
}
