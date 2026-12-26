# KhojMatrix V1.0
Portable static Hindi-first knowledge portal. Public site only; no login, database or backend. Initial content is evergreen editorial starter material, not a live news/jobs feed.

## Build
Python 3 standard library only:
    SITE_URL=https://YOUR-USERNAME.github.io/KhojMatrix python3 build.py
For any other host set SITE_URL to the eventual HTTPS base URL. The generated site is in `site/`. Upload this folder's contents to the host's web root (or project subpath). All navigation/assets use relative paths. Use GitHub Pages Actions or publish the generated folder to its publishing branch.

## Preview
    python3 -m http.server 8000 --directory site

## Content
Edit source/content.json and rebuild. Each article and category has a static page, metadata and JSON-LD. Theme uses localStorage; search is browser-side (homepage searches all starter articles; category page searches current category). Calculators are local. Use the SITE_URL build variable to generate canonical URLs and sitemap. No external runtime dependencies. Starter content can freely be replaced before publication. No claim of live job listings or live news.
