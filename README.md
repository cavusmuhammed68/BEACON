# BEACON website

Website for **BEACON: Backup-Energy-Aware Coverage for Outage-resilient Networks**, a proposed
36-month research programme of Northumbria University and Durham University. It is built to
present the programme to industry and to collect letters of support.

What it contains:

* **Home**: an animated, illustrative outage map you can zoom (buttons, scroll after a click,
  pinch, double-click), pan, open full screen and inspect area by area, the outage cascade with cited UK figures,
  why the problem needs solving now, the architecture figure and the four contributions.
* **Research**: the problem, the research question, a gap-analysis matrix against nine published
  papers, objectives, and the formal definitions of Emergency-Access-at-Risk (EaR) and the guarantee.
* **Work programme**: a server-rendered Gantt chart, every task and deliverable, risks, data and ethics.
* **EaR Lab**: an interactive Monte Carlo model (pure Python) comparing four backup strategies on
  the same simulated storms, with VaR, CVaR, a guarantee check, charts and CSV export.
* **Live visuals**: four animated, interactive visuals, one per work package: a live Monte Carlo
  risk twin with a zoomable heat map and fan chart (WP1), outage-mode control at one mast site
  under three strategies (WP2), privacy-preserving co-planning between three operators (WP3), and
  a three-day storm replay (WP4).
* **Real data**: power cuts happening now, read live from the open data portals of Northern
  Powergrid, UK Power Networks and National Grid Electricity Distribution (refreshed every five
  minutes, with a bundled real snapshot when offline), on a zoomable map of England and Wales;
  and, once you add the CSV files to `data/`, real outage durations from the historic archives
  of SP Electricity North West, UK Power Networks and SP Energy Networks.
* **Funding landscape** (`/landscape/`, linked from the home page and footer): recent UKRI and
  EPSRC awards around BEACON (CHEDDAR4, HASC, TITAN, JOINER, SAT-Guard, VPP-WARD, NIRD, D-RES)
  on a positioning chart, with sources, how BEACON connects to each, and the policy and industry
  context (Ofcom's June 2026 guidance, shared backup, the PSTN switch-off).
* **Team**: the three investigators, planned roles per work package, joint record.
* **Work with us**: value by sector, ways to take part, a **letter-of-support builder** that returns
  a Word file, and an expression-of-interest form stored in SQLite.
* **References**: the 13 sources cited on the site.

## Quick start (Windows)

1. Unzip `BEACON_website.zip` into
   `C:\Users\nfpm5\OneDrive - Northumbria University - Production Azure AD\Desktop\Proposal`
   so that you have a `...\Proposal\BEACON` folder with `run.py` inside.
2. Double-click `run_windows.bat`. The first run creates a virtual environment and installs
   the three dependencies; later runs start straight away. Your browser opens at
   http://127.0.0.1:5000.

Or in PowerShell:

```powershell
cd "C:\Users\nfpm5\OneDrive - Northumbria University - Production Azure AD\Desktop\Proposal\BEACON"
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run.py
```

If PowerShell refuses to run the activation script, use `.\.venv\Scripts\activate.bat` from
Command Prompt instead, or run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once.

Tip: OneDrive can lock files while it syncs. If installation fails with "access denied",
pause OneDrive syncing for a few minutes and try again.

## Hızlı başlangıç (Türkçe)

1. Zip dosyasını `...\Desktop\Proposal` klasörüne aç; `...\Proposal\BEACON` klasörü oluşur.
2. `run_windows.bat` dosyasına çift tıkla. İlk seferde sanal ortam kurulur ve paketler yüklenir;
   tarayıcı http://127.0.0.1:5000 adresinde açılır.
3. İletişim e-postasını göstermek için çalıştırmadan önce: `set BEACON_CONTACT_EMAIL=adres@northumbria.ac.uk`

## Settings

Set these as environment variables (all optional):

| Variable | Purpose |
| --- | --- |
| `BEACON_CONTACT_EMAIL` | Shown in the footer, on the letter preview and in the static site's contact note. |
| `BEACON_SECRET_KEY` | Session secret for production. Locally a key is created in `instance/`. |
| `BEACON_DB` | Path of the SQLite file for expressions of interest (default `instance/beacon.sqlite3`). |

## Everyday commands

```text
python run.py                      start the site (add --share to show it to others on your network)
python manage.py check             smoke-test every page and API endpoint
python manage.py test              run the unit tests
python manage.py export-interest interest.csv   export partner registrations for Excel
python build_static.py             export a Python-free copy to dist/
```

## Sharing without Python

`python build_static.py` writes `dist/`. Open `dist/index.html` directly, email the folder as a zip,
or upload it to university web space, SharePoint or GitHub Pages. In the static copy the EaR Lab
uses 18 precomputed scenarios and the letter builder runs in the browser; the interest form
becomes a contact note.

## Hosting the live site

```text
waitress-serve --listen=*:8000 wsgi:app      (Windows)
gunicorn -w 2 -b 0.0.0.0:8000 wsgi:app        (Linux)
```

Set `BEACON_SECRET_KEY` and `BEACON_CONTACT_EMAIL` first, and put the site behind HTTPS.

## Editing the content

All text lives in `beacon/content/`. Change wording, tasks, months, team details or references
there; templates and code pick it up automatically. Every UK figure carries a reference number
from `beacon/content/references.py`, and a unit test checks that each citation exists.

| File | Content |
| --- | --- |
| `project.py` | research question, contributions, objectives, cascade, work packages, risks, gap matrix |
| `team.py` | investigators, planned roles, track record, joint publication |
| `references.py` | numbered references |
| `evidence.py` | UK context figures and "why now" |
| `partners.py` | sector value, engagement options, letter checklist |

## Project structure

```text
BEACON/
  run.py  wsgi.py  manage.py  build_static.py  config.py
  beacon/
    __init__.py            application factory, citation helper, error pages, security headers
    content/               all site text (5 modules)
    models/ear.py          Emergency-Access-at-Risk Monte Carlo engine
    models/scenarios.py    preset scenarios for the static site
    models/gantt.py        SVG Gantt chart
    services/letters.py    letter-of-support builder (text, Word, browser spec)
    services/storage.py    SQLite store for expressions of interest
    services/security.py   CSRF protection and input cleaning
    routes/                pages, JSON API, partner forms
    templates/             Jinja templates
    static/                CSS, JavaScript (map, zoom, live visuals, charts), fonts, figure, outline PDF
  tests/                   unit tests for the model, the site and the letters
```

## The EaR model, in brief

A synthetic region of 48 areas, each with one mast from each of three operators. Battery backup
follows the national shares Ofcom reported (about 20% of sites hold at least one hour, about 5% at
least six). A storm draws correlated mains losses and lognormal outage durations through a
one-factor Gaussian copula. With emergency roaming, an area keeps 999 access while any of its masts
is alive. EaR is the (1-α) quantile of the share of people without 999 access; the guarantee holds
when P(L(T) ≤ ε) ≥ 1-α. All strategies run on the same storms. The model illustrates the method; it
is not calibrated to any operator's network, and the site says so wherever results appear.

## Licences

Code: for use by the BEACON team. Fonts: Barlow and Source Serif 4 under the SIL Open Font Licence
(licence texts in `beacon/static/fonts/`). The architecture figure and the two-page outline belong
to the BEACON team; remove `beacon/static/docs/BEACON_two_page_outline.pdf` if the outline should
not be shared.

## Real data

Live power cuts (no key needed):

| Network operator | Feed | Licence |
| --- | --- | --- |
| Northern Powergrid | https://northernpowergrid.opendatasoft.com/explore/dataset/live-power-cuts-data/ | Northern Powergrid Open Data Licence v1.0 |
| UK Power Networks | https://ukpowernetworks.opendatasoft.com/explore/dataset/ukpn-live-faults/ | CC BY 4.0 |
| National Grid Electricity Distribution | https://connecteddata.nationalgrid.co.uk/dataset/live-power-cuts | NGED Connected Data portal terms |

The site reads these when the Real data page or `/api/live-outages` is opened, caches them for five
minutes and falls back to `beacon/static/data/live_outages_snapshot.json` if a portal cannot be
reached. Refresh the snapshot with `python manage.py refresh-live`. Set `BEACON_LIVE_DATA=0` to
stay offline.

Historic archives (CC BY 4.0, free portal account needed): see `data/README.txt` for the four
dataset links. Save the CSV files in `data/`, or set `BEACON_KEY_ENWL`, `BEACON_KEY_UKPN` and
`BEACON_KEY_SPEN` to API keys from your portal accounts and run `python manage.py fetch-historic`.
Restart the site; the Real data page then shows customer-weighted durations, survival curves
against Ofcom's 1 h and 6 h backup shares, and the largest exceptional events.

Türkçe özet: Canlı kesinti verisi anahtarsız ve otomatik gelir. Geçmiş arşivler için portallara
ücretsiz üye olup CSV dosyalarını `data` klasörüne koyun ve siteyi yeniden başlatın.


## Publish on Streamlit Community Cloud

Streamlit cannot run Flask, so `streamlit_app.py` exports the site as static pages every five
minutes (fresh live DNO data each time) and shows them full screen through a Streamlit component.

1. On your computer, with the archive CSV files in `data/`, run
   `python manage.py export-historic`. This writes `data/historic_summary.json` (small). GitHub
   rejects files over 100 MB, so the CSV files stay on your computer (`.gitignore` excludes them)
   and the site uses the summary instead.
2. Create a GitHub repository and upload the project files (not `.venv`, not the CSV files).
3. On https://share.streamlit.io sign in with GitHub, choose **Create app**, pick the repository,
   branch `main` and main file `streamlit_app.py`. Under Advanced settings add the secret
   `BEACON_CONTACT_EMAIL = "you@example.org"`. Deploy.

Every change you push to GitHub redeploys the app.
