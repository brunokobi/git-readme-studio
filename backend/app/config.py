from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Without a token only the REST fallback works (60 req/h per server IP, approximate numbers).
    github_token: str | None = None
    # Optional pool for public deployments: "tok1,tok2,...". Requests rotate between them
    # and skip to the next one when a token hits its rate limit.
    github_tokens: str = ""
    github_api_url: str = "https://api.github.com"

    cache_ttl_seconds: int = 3 * 3600
    cache_maxsize: int = 512
    http_timeout: float = 10.0

    # Browser cache sent with /api/card (GitHub camo respects it).
    card_max_age: int = 2 * 3600
    error_max_age: int = 300

    # Geolocation for /api/visitor.svg. "{ip}" is replaced by the visitor IP.
    geo_api_url: str = "https://ipapi.co/{ip}/json/"
    geo_timeout: float = 3.0
    geo_cache_seconds: int = 600

    # Top AI news (GET → {generatedAt, items:[...]}), served by the portfolio's Netlify function.
    news_api_url: str = "https://brunokobi.tech/.netlify/functions/news-top"
    news_cache_seconds: int = 1800
    news_timeout: float = 5.0  # only the very first fetch is waited on; later ones run in the background
    news_link: str = "https://brunokobi.tech/news"

    default_theme: str = "matrix_8bit"
    # Built studio (frontend/dist). Served at "/" when the folder exists.
    frontend_dist: str = "static"
    cors_origins: str = "*"

    # Per-IP limit of *uncached* GitHub lookups and of visitor geolocations, per minute.
    # GitHub's image proxy (camo) is exempt: every README image comes through its few IPs.
    # 0 disables the limit.
    lookup_limit_per_minute: int = 20
    visitor_limit_per_minute: int = 30
    # Set when running behind a proxy (Traefik/Coolify) so X-Forwarded-For is trusted.
    trust_proxy_headers: bool = True
    # Set when the domain is proxied by Cloudflare: the real client IP is then in CF-Connecting-IP
    # (X-Real-Ip/X-Forwarded-For would only show Cloudflare's edge).
    behind_cloudflare: bool = False

    @property
    def tokens(self) -> list[str]:
        pool = [t.strip() for t in self.github_tokens.split(",") if t.strip()]
        if self.github_token and self.github_token.strip() not in pool:
            pool.insert(0, self.github_token.strip())
        return pool


settings = Settings()
