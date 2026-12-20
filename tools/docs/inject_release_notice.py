#!/usr/bin/env python3
"""Inject the pre-release notice into the generated website homepage only.

This runs after MkDocs has generated the site and PDF, so the notice is not
part of the Markdown source or the consolidated PDF.
"""

from __future__ import annotations

import argparse
import re
from html import escape
from pathlib import Path

MARKER = "<!-- ENCARVE-RELEASE-NOTICE:START -->"
END_MARKER = "<!-- ENCARVE-RELEASE-NOTICE:END -->"
CONTENT_OPEN_RE = re.compile(
    r'<(?:div|article)\b(?=[^>]*\bclass=["\'][^"\']*\bmd-content__inner\b)[^>]*>',
    re.IGNORECASE,
)


def render_notice(release_url: str) -> str:
    url = escape(release_url, quote=True)
    return f'''{MARKER}
<aside class="encarve-release-notice" aria-label="EnCarve release announcement">
  <div class="encarve-release-notice__copy">
    <strong>EnCarve v0.1.0-alpha.1 is coming</strong>
    <span>This documentation site tracks the latest development version on <code>main</code>. The first public pre-release, including its release PDF, will be published on GitHub Releases.</span>
  </div>
  <a class="encarve-release-notice__link" href="{url}">Release page</a>
</aside>
<style>
.encarve-release-notice {{
  display: flex; align-items: center; justify-content: space-between; gap: 1rem;
  margin: 0 0 1.5rem; padding: 1rem 1.15rem;
  border: 1px solid var(--md-primary-fg-color--light);
  border-left: 4px solid var(--md-accent-fg-color); border-radius: .45rem;
  background: var(--md-code-bg-color); color: var(--md-default-fg-color);
}}
.encarve-release-notice__copy {{ display: grid; gap: .25rem; line-height: 1.5; }}
.encarve-release-notice__copy strong {{ color: var(--md-accent-fg-color); }}
.encarve-release-notice__link {{
  flex: 0 0 auto; padding: .45rem .8rem; border: 1px solid var(--md-accent-fg-color);
  border-radius: .25rem; color: var(--md-default-fg-color); font-weight: 600;
}}
.encarve-release-notice__link:hover {{ color: var(--md-accent-fg-color); }}
@media (max-width: 600px) {{ .encarve-release-notice {{ align-items: flex-start; flex-direction: column; }} }}
</style>
{END_MARKER}
'''


def inject_notice(site_dir: Path, release_url: str) -> Path:
    homepage = site_dir / "index.html"
    if not homepage.is_file():
        raise FileNotFoundError(f"Generated homepage not found: {homepage}")

    html = homepage.read_text(encoding="utf-8")
    start = html.find(MARKER)
    end = html.find(END_MARKER)
    if start >= 0 and end >= start:
        end += len(END_MARKER)
        html = html[:start] + html[end:]

    match = CONTENT_OPEN_RE.search(html)
    if not match:
        raise ValueError(
            "Could not locate the MkDocs Material homepage content container "
            "(.md-content__inner); refusing to inject the release notice."
        )

    notice = render_notice(release_url)
    html = html[:match.end()] + "\n" + notice + html[match.end():]
    homepage.write_text(html, encoding="utf-8", newline="\n")
    return homepage


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site-dir", type=Path, default=Path("site"))
    parser.add_argument(
        "--release-url",
        default="https://github.com/harshn05/EnCarve/releases/tag/v0.1.0-alpha.1",
    )
    args = parser.parse_args()
    if not args.release_url.startswith("https://github.com/harshn05/EnCarve/releases/"):
        parser.error("--release-url must point to the EnCarve GitHub Releases page")
    try:
        target = inject_notice(args.site_dir, args.release_url)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"ERROR: {exc}\n")
    print(f"Injected EnCarve release notice into homepage only: {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
