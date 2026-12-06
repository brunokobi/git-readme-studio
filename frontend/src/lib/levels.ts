import type { Lang } from "../i18n";

/**
 * Themes whose look changes with the profile's level: what decides the level and the steps, per studio
 * language. Mirrors the backend formulas (anime.hunter_rank, football_manager.tier_of, tcg_card.rarity,
 * arcade.grade, base.wanted_level, rpg.RARITIES): keep both in step when a threshold changes.
 */
export interface LevelTier {
  label: string;
  rule: string;
  color: string;
}

export interface LevelGuide {
  title: string;
  how: string;
  tiers: LevelTier[];
}

type Localized = Record<Lang, LevelGuide>;

const letters = (rules: [string, string, string][]): LevelTier[] =>
  rules.map(([label, rule, color]) => ({ label, rule, color }));

const ANIME_TIERS = letters([
  ["S", "≥ 70%", "#FDE68A"],
  ["A", "≥ 58%", "#C4B5FD"],
  ["B", "≥ 46%", "#67E8F9"],
  ["C", "≥ 34%", "#86EFAC"],
  ["D", "≥ 22%", "#94A3B8"],
  ["E", "< 22%", "#64748B"],
]);

const ARCADE_TIERS = letters([
  ["S", "≥ 85%", "#FFD700"],
  ["A", "≥ 70%", "#FF3366"],
  ["B", "≥ 55%", "#00E5FF"],
  ["C", "≥ 40%", "#9FB4FF"],
  ["D", "< 40%", "#6B7AB8"],
]);

const named = (names: string[], rules: string[], colors: string[]): LevelTier[] =>
  names.map((label, i) => ({ label, rule: rules[i], color: colors[i] }));

const FOOTBALL_RULES = ["≥ 85", "75–84", "65–74", "< 65"];
const FOOTBALL_COLORS = ["#7C9BFF", "#E2B84A", "#C9D1D9", "#C07A43"];
const TCG_RULES = ["≥ 2000", "≥ 500", "≥ 100", "< 100"];
const TCG_COLORS = ["#F59E0B", "#9333EA", "#2563EB", "#9CA3AF"];
const RPG_RULES = ["★ ≥ 500", "★ ≥ 100", "★ ≥ 25", "★ ≥ 5", "★ < 5"];
const RPG_COLORS = ["#F5A524", "#C77DFF", "#5AA9FF", "#3DDC84", "#E6E9F5"];
const WANTED_TIERS = letters([
  ["★★★★★", "≥ 2000", "#FF2A85"],
  ["★★★★", "≥ 1000", "#FF2A85"],
  ["★★★", "≥ 500", "#B026FF"],
  ["★★", "≥ 150", "#00F5D4"],
  ["★", "< 150", "#00F5D4"],
]);

export const LEVELS: Record<string, Localized> = {
  anime: {
    pt: { title: "Rank de caçador (E a S)", how: "Média, em escala logarítmica, de commits, contribuições no ano, estrelas, seguidores, PRs e anos de conta. A letra e a cor do selo mudam.", tiers: ANIME_TIERS },
    en: { title: "Hunter rank (E to S)", how: "Log-scaled average of commits, contributions this year, stars, followers, PRs and account age. The badge letter and colour change.", tiers: ANIME_TIERS },
    hi: { title: "हंटर रैंक (E से S)", how: "कमिट, इस साल के योगदान, स्टार, फ़ॉलोअर, PR और खाते की उम्र का लॉग-स्केल औसत। बैज का अक्षर और रंग बदलता है।", tiers: ANIME_TIERS },
    zh: { title: "猎人等级（E 到 S）", how: "提交、今年贡献、星标、关注者、PR 和账号年限的对数平均。徽章的字母和颜色会变化。", tiers: ANIME_TIERS },
    ja: { title: "ハンターランク（E〜S）", how: "コミット・今年の貢献・スター・フォロワー・PR・アカウント年数の対数平均。バッジの文字と色が変わる。", tiers: ANIME_TIERS },
    de: { title: "Jäger-Rang (E bis S)", how: "Logarithmischer Durchschnitt aus Commits, Beiträgen dieses Jahres, Sternen, Followern, PRs und Kontoalter. Buchstabe und Farbe des Abzeichens ändern sich.", tiers: ANIME_TIERS },
  },
  football_manager: {
    pt: { title: "Cor da carta pelo geral", how: "O geral (40–99) é a média ponderada de ritmo, finalização, passe, drible, defesa e físico, que vêm de contribuições, commits, PRs, linguagens, issues e tempo de conta.", tiers: named(["Seleção do ano", "Ouro", "Prata", "Bronze"], FOOTBALL_RULES, FOOTBALL_COLORS) },
    en: { title: "Card colour by overall", how: "Overall (40–99) is the weighted average of pace, shooting, passing, dribbling, defending and physical, taken from contributions, commits, PRs, languages, issues and account age.", tiers: named(["Team of the year", "Gold", "Silver", "Bronze"], FOOTBALL_RULES, FOOTBALL_COLORS) },
    hi: { title: "ओवरऑल के हिसाब से कार्ड का रंग", how: "ओवरऑल (40–99) गति, शूटिंग, पासिंग, ड्रिब्लिंग, डिफ़ेंस और फ़िज़िकल का भारित औसत है, जो योगदान, कमिट, PR, भाषाओं, इश्यू और खाते की उम्र से आते हैं।", tiers: named(["साल की टीम", "स्वर्ण", "रजत", "कांस्य"], FOOTBALL_RULES, FOOTBALL_COLORS) },
    zh: { title: "按总评决定卡片颜色", how: "总评（40–99）是速度、射门、传球、盘带、防守和身体的加权平均，分别来自贡献、提交、PR、语言、议题和账号年限。", tiers: named(["年度最佳阵容", "金卡", "银卡", "铜卡"], FOOTBALL_RULES, FOOTBALL_COLORS) },
    ja: { title: "総合値でカードの色が決まる", how: "総合値（40〜99）はスピード・シュート・パス・ドリブル・守備・フィジカルの加重平均。貢献・コミット・PR・言語・Issue・アカウント年数から計算。", tiers: named(["年間ベストイレブン", "ゴールド", "シルバー", "ブロンズ"], FOOTBALL_RULES, FOOTBALL_COLORS) },
    de: { title: "Kartenfarbe nach Gesamtwert", how: "Der Gesamtwert (40–99) ist der gewichtete Schnitt aus Tempo, Schuss, Pass, Dribbling, Defensive und Physis – aus Beiträgen, Commits, PRs, Sprachen, Issues und Kontoalter.", tiers: named(["Mannschaft des Jahres", "Gold", "Silber", "Bronze"], FOOTBALL_RULES, FOOTBALL_COLORS) },
  },
  tcg_card: {
    pt: { title: "Raridade da carta", how: "Poder = estrelas + 2 × seguidores + commits ÷ 20. Quanto mais rara, mais forte o brilho holográfico da moldura. No deck, cada repositório tem a própria raridade pelas estrelas.", tiers: named(["Lendária", "Épica", "Rara", "Comum"], TCG_RULES, TCG_COLORS) },
    en: { title: "Card rarity", how: "Power = stars + 2 × followers + commits ÷ 20. The rarer the card, the stronger the holographic foil. In the deck, each repository has its own rarity from its stars.", tiers: named(["Legendary", "Epic", "Rare", "Common"], TCG_RULES, TCG_COLORS) },
    hi: { title: "कार्ड की दुर्लभता", how: "पावर = स्टार + 2 × फ़ॉलोअर + कमिट ÷ 20। कार्ड जितना दुर्लभ, होलोग्राफ़िक चमक उतनी तेज़। डेक में हर रिपॉज़िटरी की दुर्लभता उसके स्टार से तय होती है।", tiers: named(["पौराणिक", "महाकाव्य", "दुर्लभ", "साधारण"], TCG_RULES, TCG_COLORS) },
    zh: { title: "卡牌稀有度", how: "战力 = 星标 + 2 × 关注者 + 提交 ÷ 20。越稀有，全息闪光越强。卡组中每个仓库按自己的星标决定稀有度。", tiers: named(["传说", "史诗", "稀有", "普通"], TCG_RULES, TCG_COLORS) },
    ja: { title: "カードのレアリティ", how: "パワー = スター + 2 × フォロワー + コミット ÷ 20。レアなほどホロの輝きが強くなる。デッキでは各リポジトリがスター数で自分のレアリティを持つ。", tiers: named(["レジェンド", "エピック", "レア", "コモン"], TCG_RULES, TCG_COLORS) },
    de: { title: "Kartenseltenheit", how: "Macht = Sterne + 2 × Follower + Commits ÷ 20. Je seltener, desto stärker die Holo-Folie. Im Deck hat jedes Repository seine eigene Seltenheit nach Sternen.", tiers: named(["Legendär", "Episch", "Selten", "Gewöhnlich"], TCG_RULES, TCG_COLORS) },
  },
  arcade: {
    pt: { title: "Nota do jogador (D a S)", how: "Pontuação ponderada de commits, estrelas, PRs, seguidores, contribuições no ano e maior sequência. A letra e a cor da nota mudam.", tiers: ARCADE_TIERS },
    en: { title: "Player grade (D to S)", how: "Weighted score of commits, stars, PRs, followers, contributions this year and longest streak. The grade letter and colour change.", tiers: ARCADE_TIERS },
    hi: { title: "खिलाड़ी ग्रेड (D से S)", how: "कमिट, स्टार, PR, फ़ॉलोअर, इस साल के योगदान और सबसे लंबी स्ट्रीक का भारित स्कोर। ग्रेड का अक्षर और रंग बदलता है।", tiers: ARCADE_TIERS },
    zh: { title: "玩家评级（D 到 S）", how: "提交、星标、PR、关注者、今年贡献和最长连续天数的加权分数。评级字母和颜色会变化。", tiers: ARCADE_TIERS },
    ja: { title: "プレイヤー評価（D〜S）", how: "コミット・スター・PR・フォロワー・今年の貢献・最長連続日数の加重スコア。評価の文字と色が変わる。", tiers: ARCADE_TIERS },
    de: { title: "Spielernote (D bis S)", how: "Gewichtete Punktzahl aus Commits, Sternen, PRs, Followern, Beiträgen dieses Jahres und längster Serie. Buchstabe und Farbe der Note ändern sich.", tiers: ARCADE_TIERS },
  },
  neon_sunset: {
    pt: { title: "Nível de procurado (1 a 5 estrelas)", how: "Contribuições no último ano. Mais estrelas acesas no painel.", tiers: WANTED_TIERS },
    en: { title: "Wanted level (1 to 5 stars)", how: "Contributions in the last year. More stars light up on the panel.", tiers: WANTED_TIERS },
    hi: { title: "वांटेड लेवल (1 से 5 स्टार)", how: "पिछले साल के योगदान। पैनल पर ज़्यादा स्टार जलते हैं।", tiers: WANTED_TIERS },
    zh: { title: "通缉等级（1 到 5 星）", how: "过去一年的贡献。面板上亮起更多星星。", tiers: WANTED_TIERS },
    ja: { title: "手配レベル（星 1〜5）", how: "過去 1 年の貢献数。パネルの星が多く点灯する。", tiers: WANTED_TIERS },
    de: { title: "Fahndungslevel (1 bis 5 Sterne)", how: "Beiträge im letzten Jahr. Mehr Sterne leuchten im Panel.", tiers: WANTED_TIERS },
  },
  rpg: {
    pt: { title: "Nível do herói e raridade dos itens", how: "Nível 1–99 pelo XP = commits + 3 × PRs + 2 × issues + 5 × estrelas. No inventário, a cor de cada item (repositório) segue as estrelas dele.", tiers: named(["Lendário", "Épico", "Raro", "Incomum", "Comum"], RPG_RULES, RPG_COLORS) },
    en: { title: "Hero level and item rarity", how: "Level 1–99 from XP = commits + 3 × PRs + 2 × issues + 5 × stars. In the inventory, each item's (repository's) colour follows its stars.", tiers: named(["Legendary", "Epic", "Rare", "Uncommon", "Common"], RPG_RULES, RPG_COLORS) },
    hi: { title: "हीरो लेवल और आइटम की दुर्लभता", how: "लेवल 1–99, XP = कमिट + 3 × PR + 2 × इश्यू + 5 × स्टार। इन्वेंटरी में हर आइटम (रिपॉज़िटरी) का रंग उसके स्टार से तय होता है।", tiers: named(["पौराणिक", "महाकाव्य", "दुर्लभ", "असामान्य", "सामान्य"], RPG_RULES, RPG_COLORS) },
    zh: { title: "英雄等级与物品稀有度", how: "等级 1–99，经验 = 提交 + 3 × PR + 2 × 议题 + 5 × 星标。背包里每件物品（仓库）的颜色取决于它的星标。", tiers: named(["传说", "史诗", "稀有", "优秀", "普通"], RPG_RULES, RPG_COLORS) },
    ja: { title: "勇者のレベルとアイテムのレアリティ", how: "レベル 1〜99、経験値 = コミット + 3 × PR + 2 × Issue + 5 × スター。持ち物の各アイテム（リポジトリ）の色はスター数で決まる。", tiers: named(["レジェンド", "エピック", "レア", "アンコモン", "コモン"], RPG_RULES, RPG_COLORS) },
    de: { title: "Heldenstufe und Item-Seltenheit", how: "Stufe 1–99 aus EP = Commits + 3 × PRs + 2 × Issues + 5 × Sterne. Im Inventar richtet sich die Farbe jedes Items (Repositorys) nach seinen Sternen.", tiers: named(["Legendär", "Episch", "Selten", "Ungewöhnlich", "Gewöhnlich"], RPG_RULES, RPG_COLORS) },
  },
};

export function levelGuide(themeId: string, lang: Lang): LevelGuide | null {
  return LEVELS[themeId]?.[lang] ?? null;
}
