# watarutakeda.com

Personal academic website of Wataru Takeda, in English (`/`) and Japanese (`/ja/`).
Plain HTML/CSS built by a small Python script; no packages to install. Hosted free on GitHub Pages.

## Edit the site

| What | Where |
| --- | --- |
| Name, links, email, labels (both languages) | `content/site.toml` |
| Page text | `content/en/*.html`, `content/ja/*.html` |
| Publications | `content/publications.toml` |
| Headshot | `static/img/headshot.jpg` (square, ~600×600) |
| Research figures | `static/img/research-glass.jpg`, `research-crystallization.jpg`, `research-laser.jpg`, `research-topology.jpg` |
| CV PDF | `static/files/cv.pdf` — regenerate from the CV page with `python3 tools/make_cv_pdf.py` (then rebuild) |
| Look and feel | `static/style.css` |

Images and the CV appear automatically once the files exist; until then they are hidden.

## Preview locally

```bash
python3 tools/build_site.py            # builds into _site/ and checks links
python3 -m http.server -d _site 8000   # open http://localhost:8000
python3 tools/build_site.py --strict   # fails if any "TODO" is left — run before going live
```

Requires Python 3.11+.

## First-time setup

1. **Create the repository.** On GitHub, create a public repository named `<your-username>.github.io` and push this folder to its `main` branch:
   ```bash
   git init -b main
   git add .
   git commit -m "Initial site"
   git remote add origin https://github.com/<your-username>/<your-username>.github.io.git
   git push -u origin main
   ```
2. **Turn on Pages.** Repository → Settings → Pages → *Build and deployment* → Source: **GitHub Actions**. The workflow in `.github/workflows/pages.yml` then builds and publishes on every push to `main`.
3. **Buy the domain** `watarutakeda.com` (e.g. Cloudflare Registrar or Porkbun).
4. **Point DNS to GitHub** at the registrar:
   - `A` records for `@` → `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`
   - `AAAA` records for `@` → `2606:50c0:8000::153`, `2606:50c0:8001::153`, `2606:50c0:8002::153`, `2606:50c0:8003::153`
   - `CNAME` record for `www` → `<your-username>.github.io`
   - On Cloudflare, set these records to **DNS only** (grey cloud).
5. **Connect the domain.** Settings → Pages → Custom domain: `watarutakeda.com` → Save. After the DNS check passes, tick **Enforce HTTPS**. The build already writes the `CNAME` file into the published site, so keep `domain = "watarutakeda.com"` in `content/site.toml`.
6. **Recommended:** verify the domain under your GitHub account (Settings → Pages → Add a domain) to prevent takeover.

DNS changes can take from a few minutes up to a day to take effect.
