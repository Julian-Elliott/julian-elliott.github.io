# Julian Elliott · lab notebook

The source of [julian-elliott.github.io](https://julian-elliott.github.io/): a notebook of investigations,
kept in public. Each entry is an A4 sheet with its data, the checks that were run, margin notes on
provenance, arithmetic, assumptions and uncertainty, and a ledger of the claims that didn't survive.

- **Spine** (left): GB grid carbon intensity, daily mean, from [DS-001](https://databased.business/datasheets/ds-001/).
  Entries pin to the dates they are about. `.github/workflows/spine.yml` refreshes it daily and deploys the page.
- **Fig. 1** fetches today's South Wales and GB national series from the NESO API when the page loads,
  with the bundled snapshot (`src/data/days.json`) as the fallback.
- **Fig. 3 and the ledger** come from `scripts/year_test.py`, which runs sheet 02's claims on a year of DS-001. The
  prose reads its numbers from `src/data/year-test.json`, so the text and the test can't disagree.
- **Read as** presets rearrange the copy for a reader's question and encode it in the URL (`#q=home`).
- **Export PDF** prints exactly the configured copy: the print stylesheet hides the chrome, one sheet per page.

## Develop

```sh
npm install
npm run dev        # http://localhost:4321
npm run build      # static site in dist/
npm run preview    # serve dist/
```

## Deploy

`.github/workflows/deploy.yml` builds and deploys on every push to `main`. The workflow enables GitHub Pages with
the **GitHub Actions** source on its first run; if the repository was previously set to deploy from a branch, check
**Settings → Pages → Build and deployment → Source** says *GitHub Actions*.

Data: NESO Carbon Intensity API, https://api.carbonintensity.org.uk, licence CC BY 4.0, mostly by way of DS-001. Attribute NESO.
