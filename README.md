# Isula Games: studio site

Static site served by GitHub Pages at <https://math-mo.github.io/> (branch `main`, root folder).
English at `/`, French under `/fr/`. No JavaScript, no cookies, no third-party file.

The HTML in this repository is generated: do not edit it by hand.

## Rebuild

```sh
python3 build.py            # writes every page, sitemap.xml, robots.txt, app-ads.txt, 404.html
python3 tools/check_site.py # links, images, language twins, one <h1>, descriptions, JSON-LD
git add -A && git commit -m "..." && git push
```

Python 3 standard library only. Nothing to install, no server to start.

## Where things are

| What | Where |
| --- | --- |
| Studio name, tagline, e-mail, site address, publisher, host, date of the legal pages | the `SITE` block at the top of `build.py` |
| Interface words in both languages | `UI` in `build.py` |
| The games (texts, FAQ, privacy policy, prices, pictures to show) | `GAMES` in `build.py`, one entry per game |
| Studio pages (home, studio, press, contact, legal) | section 4 of `build.py` |
| Styles | `assets/site.css` (hand-written) |
| Pictures, font, logo, share images, press zip | made by `tools/make_assets.py` |

## Add a game

1. **Pictures.** Add an entry to `GAME_ART` in `tools/make_assets.py` (icon, screenshots, illustrations,
   cut-out characters, share image) and run `python3 tools/make_assets.py`. It needs `cwebp`, `sips` and
   `ffmpeg`, and writes `assets/games/<slug>/` and `press/<slug>/`.
2. **Data.** Add one entry to `GAMES` in `build.py`. Copy the Junkpaws entry for a game with its own page,
   support page and privacy policy (`'pages': True`), or the Lanternhold entry for a game that is only listed
   with a typographic card and a link to its own site (`'link'`). The `theme` colours of the entry style its
   pages and cards.
3. **Rebuild** with `python3 build.py`, check with `python3 tools/check_site.py`, commit, push.

The game then appears on the home grid, the games page, the footer, the press kit, the site privacy page and
the sitemap, in both languages.

## Change the studio name

Edit `SITE['name']` (and the tagline if needed) in `build.py`, run `python3 tools/make_assets.py --force`
(the logo with text and the share images carry the name), then `python3 build.py`.
The texts that explain the word "Isula" are in `HOME`, `STUDIO_PAGE` and `PRESS_PAGE`.

## Fixed files

- `app-ads.txt`: the AdMob seller line, written by `build.py`.
- `assets/fonts/`: Baloo 2 ExtraBold reduced to Latin characters, with its licence (SIL OFL 1.1).
