import { useEffect, useMemo, useState, type FormEvent } from "react";
import CodeExporter from "./components/CodeExporter";
import LivePreview from "./components/LivePreview";
import ThemeSelector from "./components/ThemeSelector";
import LevelGuide from "./components/LevelGuide";
import VisitorRadar from "./components/VisitorRadar";
import StackPicker from "./components/StackPicker";
import { LANGS, isLang, useI18n } from "./i18n";
import {
  CONTACTS,
  FALLBACK_THEMES,
  achievementsUrl,
  actionsSnippet,
  readmeSnippet,
  stackUrl,
  cardUrl,
  contactBadges,
  demoSnakeUrl,
  madeWithBadge,
  newsUrl,
  NEWS_LIMITS,
  demoUrl,
  htmlSnippet,
  isValidUsername,
  markdownSnippet,
  normalizeUsername,
  readUrlState,
  snakeUrl,
  supportsFull,
  supportsLight,
  defaultMode,
  visitorUrl,
  writeUrlState,
} from "./lib/studio";
import type { CardOptions, ContactKind, Contacts, ExportFormat, Layout, Mode, StackCatalog, ThemesResponse } from "./types";

const initial = readUrlState();

function useDebounced<T>(value: T, delay: number): T {
  const [debounced, setDebounced] = useState(value);
  useEffect(() => {
    const id = window.setTimeout(() => setDebounced(value), delay);
    return () => window.clearTimeout(id);
  }, [value, delay]);
  return debounced;
}

export default function App() {
  const { t, lang, setLang } = useI18n();
  const [catalog, setCatalog] = useState<ThemesResponse>(FALLBACK_THEMES);
  const [input, setInput] = useState(initial.user ?? "");
  const [user, setUser] = useState(initial.user ?? "");
  const [inputError, setInputError] = useState("");
  const [theme, setTheme] = useState(initial.theme ?? "matrix_8bit");
  const [mode, setMode] = useState<Mode>(initial.mode ?? defaultMode(initial.theme ?? "matrix_8bit"));
  // a mode the user chose with the Dark/Light switch: from then on it is a filter for every theme (thumbnails and
  // theme changes); until then each theme shows in its own default mode. A shared link with a non-default mode counts.
  const [pickedMode, setPickedMode] = useState<Mode | null>(
    initial.mode && initial.mode !== defaultMode(initial.theme ?? "matrix_8bit") ? initial.mode : null,
  );
  const [hide, setHide] = useState<string[]>(initial.hide ?? []);
  const [customTitle, setCustomTitle] = useState(initial.customTitle ?? "");
  const [layout, setLayout] = useState<Layout>(initial.layout ?? "full");
  const [snake, setSnake] = useState(initial.snake ?? true);
  const [news, setNews] = useState(initial.news ?? true);  // AI news on by default
  const [newsLimit, setNewsLimit] = useState(initial.newsLimit ?? 5);
  const [madeWith, setMadeWith] = useState(initial.madeWith ?? true);  // "made with" badge on by default
  const [achievements, setAchievements] = useState(initial.achievements ?? true);  // achievements card on by default
  const [stack, setStack] = useState<string[]>(initial.stack ?? []);
  const [stackCatalog, setStackCatalog] = useState<StackCatalog | null>(null);
  const [contactInput, setContactInput] = useState<Contacts>(initial.contacts ?? {});

  useEffect(() => {
    fetch("/api/themes")
      .then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
      .then((data: ThemesResponse) => setCatalog(data))
      .catch(() => undefined); // keep the built-in list
    fetch("/api/stack/catalog")
      .then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
      .then((data: StackCatalog) => setStackCatalog(data))
      .catch(() => undefined);
  }, []);

  const themeInfo = catalog.themes.find((t) => t.id === (catalog.aliases[theme] ?? theme)) ?? catalog.themes[0];
  const title = useDebounced(customTitle, 450);
  const contacts = useDebounced(contactInput, 500);
  const options: CardOptions = { user, theme: themeInfo.id, mode, hide, customTitle: title, layout, snake, news, newsLimit, madeWith, stack, achievements, lang, contacts };

  useEffect(() => {
    writeUrlState(options, lang);
  }, [user, themeInfo.id, mode, hide, title, layout, snake, news, newsLimit, madeWith, stack, achievements, contacts, lang]);

  const previewSrc = user ? cardUrl(options, themeInfo, "") : demoUrl(options, themeInfo);
  const badges = contactBadges(options, themeInfo, "", t.contactText);
  const setContact = (kind: ContactKind, value: string) => setContactInput((c) => ({ ...c, [kind]: value }));
  const newsSrc = newsUrl(options, themeInfo, "");
  const made = madeWithBadge(options, themeInfo, t.snippet, "");
  const stackSrc = stackUrl(options, themeInfo, "");
  const achievementsSrc = achievementsUrl(options, themeInfo, "");
  const snakeSrc = user ? snakeUrl(options, themeInfo, "") : demoSnakeUrl(options, themeInfo);
  const snippets: Record<ExportFormat, string> = useMemo(
    () => ({
      markdown: user ? markdownSnippet(options, themeInfo, t.snippet, t.contactText) : "",
      html: user ? htmlSnippet(options, themeInfo, t.snippet, t.contactText) : "",
      actions: user ? actionsSnippet(options, themeInfo, t.snippet, t.contactText) : "",
      readme: user ? readmeSnippet(options, themeInfo, t.snippet, t.contactText) : "",
    }),
    [user, themeInfo, mode, hide, title, layout, snake, news, newsLimit, madeWith, stack, achievements, contacts, t, lang],
  );

  const onLoadProfile = (event: FormEvent) => {
    event.preventDefault();
    const name = normalizeUsername(input);
    if (!name) {
      setUser("");
      setInputError("");
      return;
    }
    if (!isValidUsername(name)) {
      setInputError(t.invalidUser);
      return;
    }
    setInputError("");
    setInput(name);
    setUser(name);
  };

  const selectTheme = (id: string) => {
    setTheme(id);
    const picked = catalog.themes.find((t) => t.id === id);
    // each theme opens in its own default mode: the game themes in dark, the last four in light
    const natural: Mode = picked?.default_mode === "light" && supportsLight(picked) ? "light" : "dark";
    setMode(pickedMode && (pickedMode === "dark" || supportsLight(picked)) ? pickedMode : natural);
  };

  const toggleHide = (key: string) =>
    setHide((current) => (current.includes(key) ? current.filter((k) => k !== key) : [...current, key]));

  return (
    <div className="min-h-screen bg-slate-950 text-slate-200">
      <header className="border-b border-slate-800/80">
        <div className="mx-auto flex max-w-7xl items-center gap-3 px-4 py-4 sm:px-6">
          <span aria-hidden="true" className="text-3xl drop-shadow-[0_0_8px_#42c920]">🛸</span>
          <div className="min-w-0 flex-1">
            <h1 className="glow-brand text-xl font-bold">Git README Studio BK</h1>
            <p className="text-xs text-slate-400">{t.tagline}</p>
          </div>
          <label className="flex items-center gap-2">
            <span className="sr-only">{t.language}</span>
            <span aria-hidden="true" className="text-lg">🌐</span>
            <select
              value={lang}
              onChange={(e) => isLang(e.target.value) && setLang(e.target.value)}
              aria-label={t.language}
              className="hud-label cursor-pointer rounded-full border border-slate-700 bg-black px-3 py-1 text-[11px] text-emerald-500 transition hover:border-emerald-500 focus:border-emerald-500 focus:outline-none"
            >
              {LANGS.map((l) => (
                <option key={l.id} value={l.id}>
                  {l.label}
                </option>
              ))}
            </select>
          </label>
          <a
            href="https://brunokobi.tech"
            target="_blank"
            rel="noopener noreferrer"
            className="hud-label hidden rounded-full border border-slate-700 bg-emerald-500/10 px-3 py-1 text-[11px] text-emerald-500 transition hover:border-emerald-500 hover:shadow-glow sm:inline-block"
          >
            brunokobi.tech ↗
          </a>
        </div>
      </header>

      <main className="mx-auto grid max-w-7xl gap-6 px-4 py-6 sm:px-6 lg:grid-cols-[minmax(0,420px)_minmax(0,1fr)]">
        <aside className="space-y-6">
          <form onSubmit={onLoadProfile} className="rounded-2xl border border-slate-800 bg-slate-900/60 p-4">
            <label htmlFor="user" className="mb-2 block hud-label text-xs font-semibold tracking-widest text-emerald-500">
              {t.userLabel}
            </label>
            <div className="flex gap-2">
              <div className="relative flex-1">
                <span className="pointer-events-none absolute inset-y-0 left-3 flex items-center text-slate-500">@</span>
                <input
                  id="user"
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  placeholder="octocat"
                  autoComplete="off"
                  spellCheck={false}
                  aria-invalid={!!inputError}
                  aria-describedby={inputError ? "user-error" : undefined}
                  className="w-full rounded-lg border border-slate-700 bg-slate-950 py-2 pl-7 pr-3 text-sm text-white placeholder:text-slate-600 focus:border-emerald-400 focus:outline-none"
                />
              </div>
              <button
                type="submit"
                className="rounded-lg bg-emerald-500 px-4 py-2 text-sm font-semibold text-slate-950 transition hover:bg-emerald-400"
              >
                {t.loadProfile}
              </button>
            </div>
            {inputError && (
              <p id="user-error" className="mt-2 text-xs text-rose-300">
                {inputError}
              </p>
            )}
          </form>

          <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-4">
            <span className="mb-3 block hud-label text-xs font-semibold tracking-widest text-emerald-500">{t.themesHeading}</span>
            <ThemeSelector themes={catalog.themes} selected={themeInfo.id} mode={pickedMode} onSelect={selectTheme} />
          </div>

          <div className="space-y-4 rounded-2xl border border-slate-800 bg-slate-900/60 p-4">
            <div>
              <span className="mb-2 block hud-label text-xs font-semibold tracking-widest text-emerald-500">{t.mode}</span>
              <div className="inline-flex rounded-lg border border-slate-700 p-0.5">
                {(["dark", "light"] as Mode[]).map((m) => (
                  <button
                    key={m}
                    type="button"
                    disabled={m === "light" && !supportsLight(themeInfo)}
                    onClick={() => {
                      setMode(m);
                      setPickedMode(m);
                    }}
                    aria-pressed={mode === m}
                    className={`rounded-md px-3 py-1 text-sm transition disabled:cursor-not-allowed disabled:opacity-40 ${
                      mode === m && (m === "dark" || supportsLight(themeInfo)) ? "bg-slate-700 text-white" : "text-slate-400"
                    }`}
                  >
                    {m === "dark" ? t.dark : t.light}
                  </button>
                ))}
              </div>
              {!supportsLight(themeInfo) && <p className="mt-1 text-xs text-slate-500">{t.darkOnly}</p>}
            </div>

            <div>
              <span className="mb-2 block hud-label text-xs font-semibold tracking-widest text-emerald-500">{t.layout}</span>
              <div className="inline-flex rounded-lg border border-slate-700 p-0.5">
                {(["full", "compact"] as Layout[]).map((l) => (
                  <button
                    key={l}
                    type="button"
                    disabled={l === "full" && !supportsFull(themeInfo)}
                    onClick={() => setLayout(l)}
                    aria-pressed={layout === l}
                    className={`rounded-md px-3 py-1 text-sm transition disabled:cursor-not-allowed disabled:opacity-40 ${
                      layout === l && (l === "compact" || supportsFull(themeInfo)) ? "bg-slate-700 text-white" : "text-slate-400"
                    }`}
                  >
                    {l === "compact" ? t.compact : t.full}
                  </button>
                ))}
              </div>
            </div>

            <div>
              <span className="mb-2 block hud-label text-xs font-semibold tracking-widest text-emerald-500">{t.extras}</span>
              <label className="flex cursor-pointer items-start gap-3 rounded-lg border border-slate-700 p-3 hover:border-slate-500">
                <input
                  type="checkbox"
                  checked={snake}
                  onChange={(e) => setSnake(e.target.checked)}
                  className="mt-0.5 h-4 w-4 accent-emerald-500"
                />
                <span>
                  <span className="block text-sm text-white">{t.gameLabel(themeInfo.game)}</span>
                  <span className="block text-xs text-slate-400">{t.gameHint}</span>
                </span>
              </label>
              <label className="mt-2 flex cursor-pointer items-start gap-3 rounded-lg border border-slate-700 p-3 hover:border-slate-500">
                <input
                  type="checkbox"
                  checked={news}
                  onChange={(e) => setNews(e.target.checked)}
                  className="mt-0.5 h-4 w-4 accent-emerald-500"
                />
                <span className="min-w-0 flex-1">
                  <span className="block text-sm text-white">{t.newsLabel}</span>
                  <span className="block text-xs text-slate-400">{t.newsHint}</span>
                  {news && (
                    <span className="mt-2 flex gap-1">
                      {NEWS_LIMITS.map((n) => (
                        <button
                          key={n}
                          type="button"
                          onClick={(e) => {
                            e.preventDefault();
                            setNewsLimit(n);
                          }}
                          className={`rounded-md border px-2 py-0.5 text-xs ${newsLimit === n ? "border-emerald-400 bg-emerald-500/15 text-emerald-200" : "border-slate-600 text-slate-300 hover:border-slate-400"}`}
                        >
                          {t.top(n)}
                        </button>
                      ))}
                    </span>
                  )}
                </span>
              </label>
              <label className="mt-2 flex cursor-pointer items-start gap-3 rounded-lg border border-slate-700 p-3 hover:border-slate-500">
                <input
                  type="checkbox"
                  checked={achievements}
                  onChange={(e) => setAchievements(e.target.checked)}
                  className="mt-0.5 h-4 w-4 accent-emerald-500"
                />
                <span>
                  <span className="block text-sm text-white">{t.achievementsLabel}</span>
                  <span className="block text-xs text-slate-400">{t.achievementsHint}</span>
                </span>
              </label>
              <label className="mt-2 flex cursor-pointer items-start gap-3 rounded-lg border border-slate-700 p-3 hover:border-slate-500">
                <input
                  type="checkbox"
                  checked={madeWith}
                  onChange={(e) => setMadeWith(e.target.checked)}
                  className="mt-0.5 h-4 w-4 accent-emerald-500"
                />
                <span>
                  <span className="block text-sm text-white">{t.madeWithLabel}</span>
                  <span className="block text-xs text-slate-400">{t.madeWithHint}</span>
                </span>
              </label>
            </div>

            <StackPicker catalog={stackCatalog} selected={stack} onChange={setStack} />

            <details className="group rounded-lg border border-slate-700 p-3" open={Object.values(contactInput).some(Boolean)}>
              <summary className="cursor-pointer select-none text-sm text-white">
                {t.contacts} <span className="text-xs text-slate-400">{t.contactsOptional}</span>
              </summary>
              <p className="mt-2 text-xs text-slate-400">{t.contactsHint}</p>
              <div className="mt-3 grid grid-cols-1 gap-2 sm:grid-cols-2">
                {CONTACTS.map(({ kind }) => (
                  <label key={kind} className="block">
                    <span className="mb-1 block text-xs text-slate-400">{t.contactText[kind].label}</span>
                    <input
                      value={contactInput[kind] ?? ""}
                      maxLength={80}
                      onChange={(e) => setContact(kind, e.target.value)}
                      placeholder={t.contactText[kind].placeholder}
                      autoComplete="off"
                      className="w-full rounded-md border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-sm text-white placeholder:text-slate-600 focus:border-emerald-400 focus:outline-none"
                    />
                  </label>
                ))}
              </div>
              <p className="mt-2 text-xs text-slate-500">{t.phoneNote}</p>
            </details>

            <div>
              <label htmlFor="title" className="mb-2 block hud-label text-xs font-semibold tracking-widest text-emerald-500">
                {t.titleLabel}
              </label>
              <input
                id="title"
                value={customTitle}
                maxLength={24}
                onChange={(e) => setCustomTitle(e.target.value)}
                placeholder={t.titlePlaceholder}
                className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-white placeholder:text-slate-600 focus:border-emerald-400 focus:outline-none"
              />
            </div>

            <fieldset>
              <legend className="mb-2 block hud-label text-xs font-semibold tracking-widest text-emerald-500">{t.hideLabel}</legend>
              <div className="flex flex-wrap gap-2">
                {catalog.hideable.map((key) => {
                  const on = hide.includes(key);
                  return (
                    <button
                      key={key}
                      type="button"
                      aria-pressed={on}
                      onClick={() => toggleHide(key)}
                      className={`rounded-full border px-3 py-1 text-xs transition ${
                        on ? "border-rose-400/60 bg-rose-500/10 text-rose-200 line-through" : "border-slate-700 text-slate-300 hover:border-slate-500"
                      }`}
                    >
                      {t.hideLabels[key] ?? key}
                    </button>
                  );
                })}
              </div>
            </fieldset>
          </div>
        </aside>

        <section className="min-w-0 space-y-6">
          <LivePreview src={previewSrc} isSample={!user} username={user} />
          <LevelGuide themeId={themeInfo.id} />
          {(snake || achievements) && (
            <div className={`grid gap-6 ${snake && achievements ? "xl:grid-cols-2" : "xl:mx-auto xl:w-1/2"}`}>
              {snake && <LivePreview src={snakeSrc} isSample={!user} username={user} kind="snake" />}
              {achievements && <LivePreview src={achievementsSrc} isSample={!user} username={user} kind="achievements" />}
            </div>
          )}
          {stack.length > 0 && <LivePreview src={stackSrc} isSample={false} username={user} kind="stack" />}
          {news && <LivePreview src={newsSrc} isSample={false} username={user} kind="news" />}
          {(badges.length > 0 || madeWith) && (
            <div className="space-y-3 rounded-2xl border border-slate-800 bg-slate-900/60 p-4">
              {badges.length > 0 && (
                <>
                  <p className="text-xs text-slate-400">{t.contactsHeading}</p>
                  <div className="flex flex-wrap justify-center gap-2">
                    {badges.map((b) => (
                      <a key={b.kind} href={b.href} target="_blank" rel="noopener noreferrer">
                        <img src={b.src} alt={b.label} className="h-10" />
                      </a>
                    ))}
                  </div>
                </>
              )}
              {madeWith && (
                <div className="flex justify-center">
                  <a href={made.href} target="_blank" rel="noopener noreferrer">
                    <img src={made.src} alt={made.alt} className="h-10" />
                  </a>
                </div>
              )}
            </div>
          )}
          <CodeExporter snippets={snippets} disabled={!user} />
          <VisitorRadar src={visitorUrl(themeInfo.id, supportsLight(themeInfo) ? mode : "dark", lang)} />
        </section>
      </main>

      <footer className="border-t border-slate-800/80 py-6 text-center text-xs text-slate-500">
        <p>{t.footer.privacy}</p>
        <p className="mt-3 flex flex-wrap items-center justify-center gap-x-4 gap-y-2">
          <a
            href="https://github.com/sponsors/brunokobi"
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1.5 rounded-full border border-pink-400/40 px-3 py-1 text-pink-200 transition hover:border-pink-300 hover:bg-pink-500/10"
          >
            <span aria-hidden="true">♥</span> {t.footer.sponsor}
          </a>
          <a
            href="https://github.com/brunokobi/git-readme-studio"
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1.5 rounded-full border border-slate-700 px-3 py-1 text-slate-300 transition hover:border-slate-500 hover:text-white"
          >
            <span aria-hidden="true">★</span> {t.footer.code}
          </a>
          <a
            href="https://brunokobi.tech"
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1.5 rounded-full border border-slate-700 bg-emerald-500/10 px-3 py-1 text-emerald-500 transition hover:border-emerald-500 hover:shadow-glow"
          >
            <span aria-hidden="true">👽</span> {t.footer.portfolio}
          </a>
        </p>
        <p className="mt-3">{t.footer.rights}</p>
      </footer>
    </div>
  );
}
