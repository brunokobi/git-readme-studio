"""Generate a card from the command line (used by the GitHub Action, no server needed).

    python -m app.cli --user octocat --theme neon_sunset --out stats.svg
"""

import argparse
import asyncio
import sys
from pathlib import Path

from .github_service import GitHubError, UserNotFound, get_user_stats
from .sample import sample_stats
from .themes import THEMES, build_options, get_theme


async def _main(args: argparse.Namespace) -> int:
    theme = get_theme(args.theme)
    opts = build_options(args.mode, args.hide, args.custom_title, args.layout)
    try:
        stats = sample_stats() if args.sample else await get_user_stats(args.user)
        svg = theme.render(stats, opts)
        code = 0
    except UserNotFound:
        svg = theme.render_error("404 // USER NOT FOUND", f"@{args.user} does not exist on GitHub", opts)
        code = 2
    except GitHubError as exc:
        svg = theme.render_error("GITHUB UNAVAILABLE", str(exc), opts)
        code = 3
    Path(args.out).write_text(svg, encoding="utf-8")
    print(f"wrote {args.out} ({theme.id})", file=sys.stderr)
    return code


def main() -> None:
    parser = argparse.ArgumentParser(description="Git README Studio card generator")
    parser.add_argument("--user", help="GitHub username")
    parser.add_argument("--theme", default="matrix_8bit", choices=sorted(THEMES))
    parser.add_argument("--mode", default="dark", choices=["dark", "light"])
    parser.add_argument("--hide", default="")
    parser.add_argument("--custom-title", default=None)
    parser.add_argument("--layout", default="compact", choices=["compact", "full"])
    parser.add_argument("--out", default="stats.svg")
    parser.add_argument("--sample", action="store_true", help="render the built-in sample profile")
    args = parser.parse_args()
    if not args.sample and not args.user:
        parser.error("--user is required (or use --sample)")
    raise SystemExit(asyncio.run(_main(args)))


if __name__ == "__main__":
    main()
