# seangreene.github.io

My personal site, built with [Baker](https://github.com/datadesk/baker) and published to GitHub Pages.

## Working on it

```sh
npm install
npm start        # local server with live reload
npm run build    # production build into _dist/
```

## Where things live

- `_data/meta.aml` — everything you'd normally edit: name, tagline, page description, contact links, the About me bio, the work sections, the category list, the Work list, awards and honors ([ArchieML](http://archieml.org/) format). Instructions are in the comments at the top of the portfolio section. Tags and the filter bar only appear once stories have categories
- `index.html` — the home page template
- `styles/app.scss` — all styles (light and dark mode follow the reader's system setting)
- `assets/` — images and other files, copied as-is

## Thumbnails

Drop a full-size screenshot into `assets/images/thumbs/`, put its filename on the story's `image:` line in `_data/meta.aml`, then run:

```sh
python3 _workspace/optimize_thumbs.py
```

It resizes anything over 1200px wide or 300 KB, picks JPG or PNG (whichever is smaller), updates `meta.aml` if the extension changes, and moves the original to `_workspace/thumb-originals/` (ignored by git). Add `--dry-run` to preview. `_workspace/fetch_thumbs.py` grabs a story's social-share image as a starting point.

## Publishing

Every push to `master` runs `.github/workflows/deploy.yml`, which builds the site and publishes it.
In the repo's Settings > Pages, "Source" must be set to "GitHub Actions".

## Custom domain

To move to seangreene.news:

1. Buy the domain and point its DNS at GitHub Pages (four `A` records for the apex domain, plus a `CNAME` for `www` pointing to `seangreene.github.io`).
2. In Settings > Pages, enter `seangreene.news` as the custom domain and turn on "Enforce HTTPS" once the certificate is ready.
3. Change `SITE_DOMAIN` in the workflow to `https://seangreene.news/` so canonical and social-card links use the new address.

No `CNAME` file is needed when publishing through Actions. The old github.io address keeps working and redirects to the custom domain.
