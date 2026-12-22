# Documentation Website

The repository is the source of truth. `tools/docs/build_docs.py` recursively discovers `.md` files anywhere in the repository, preserving their relative folder structure. The root `README.md` becomes the website home page. Nested `README.md` files become section index pages.

Discovery uses a pruned top-down directory walk. Generated and cache directories are removed from the walk before descent. The Markdown inventory is collected once and reused for navigation generation and documentation staging.

The generated root `docs/` directory is disposable build output. It is excluded from discovery, while nested source directories named `docs` remain included. Every build deletes and recreates the generated root `docs/` directory.

Locally referenced images and other assets are copied when their paths resolve inside the repository. Remote URLs are left unchanged.

The same staging command installs the website branding assets, social preview image and stylesheet into the generated `docs/` tree. Their persistent sources live under `tools/docs/assets/` and `tools/docs/site.css`; they are never stored manually inside the disposable `docs/` directory. The EnCarve header mark uses an optimized PNG, while the browser favicon uses a multi-resolution ICO. The Material theme override lives at `tools/docs/overrides/main.html` and is loaded directly through `theme.custom_dir`; it is not copied into `docs/`. It adds site-wide Open Graph and Twitter Card metadata with an absolute GitHub Pages image URL, allowing LinkedIn and other social platforms to generate a large preview when the documentation website is shared. The metadata is not visible page content; the preview image is not inserted into the rendered documentation or the PDF. MkDocs resolves the staged image and stylesheet relative to `docs_dir`, while the template override path is relative to the MkDocs configuration file. The configured GitHub Pages project-site base path (`/EnCarve/`) also applies during local preview.

## Navigation ordering

`tools/docs/docs-order.yml` optionally controls the order shown in MkDocs and the consolidated PDF. Its default is `auto`, which leaves native MkDocs automatic navigation unchanged. Markdown discovery and staging remain recursive in every mode, so the manifest does not control which files are included.

Set `defaults.ordering` to `auto`, `manual`, or `mixed`. Manual mode requires every discovered Markdown document to be listed. Mixed mode places explicitly ordered entries first and appends unlisted pages in path order. Entries support `title`, `source`, `pages`, and nested `children`.

When explicit navigation is requested, the build creates the temporary `mkdocs.generated.yml` configuration. It is generated output and must not be edited or committed. With auto ordering, the normal `mkdocs.yml` is used.

## Releases and errata

Version-specific release information and formal documentation corrections are maintained as repository Markdown under `tools/docs/releases/` and `tools/docs/errata/`. Both collections are included in the explicit navigation manifest, so they appear as separate top-level sections on the documentation website. Both page types are excluded from the consolidated reference PDF using the MkDocs Exporter per-page PDF configuration. Add each new release or erratum as a separate Markdown file and register it in `tools/docs/docs-order.yml`; do not overwrite earlier records. Release pages link to the corresponding GitHub release, while errata pages identify the affected artifact, exact correction, impact, and verification method.

## Local preview

```cmd
python -m pip install -r requirements-docs.txt
python tools/docs/build_docs.py
if exist mkdocs.generated.yml (python -m mkdocs serve --config-file mkdocs.generated.yml) else (python -m mkdocs serve)
```

## Generate a consolidated PDF locally

Run `Build-PDF.cmd` from CMD at the repository root. The script performs the following sequence:

1. Installs the website and PDF documentation dependencies.
2. Runs the documentation regression test suite.
3. Ensures Playwright Chromium is installed.
4. Stages repository Markdown, generates navigation when configured, copies local assets, and prepares the staged documentation for PDF output.
5. Builds the consolidated site and PDF with MkDocs.
6. Adds the centered, clickable source-commit header to the generated PDF.
7. Adds the EnCarve logo to the PDF header and runs the PDF layout validator.

The PDF build also prepares the staged MSYS2 package-install command for reliable line wrapping. This preparation changes generated files under `docs/`, not the repository's source Markdown.

Local output: `site\pdf\EnCarve-Documentation.pdf`

## Online reference manual

The GitHub Actions documentation workflow generates the consolidated PDF and publishes it with the website:

https://harshn05.github.io/EnCarve/pdf/EnCarve-Documentation.pdf

The PDF is generated as part of the site build and is not committed.

## Tests

Run `Tests\Documentation\Run-Tests.cmd` from the repository root.

## Deployment

Every push to `main` triggers `.github/workflows/docs.yml`. The workflow stages Markdown, builds the MkDocs Material site and reference PDF, and deploys both to GitHub Pages.

Set repository Settings → Pages → Build and deployment → Source to **GitHub Actions**.
