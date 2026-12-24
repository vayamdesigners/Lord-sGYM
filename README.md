# Lord's Gym website

39 pages of plain HTML, CSS and JavaScript, ready in `site/`. Nothing to install and no build needed to publish.

| Section | Address | Colour |
| --- | --- | --- |
| Home | `/` | navy |
| Wellness: sugar, thyroid, weight, BP, PCOS, liver, menopause, low muscle | `/wellness` | magenta |
| Training | `/training` | charcoal |
| The plan, and the thali | `/plan` | gold |
| Knowledge Hub and its 22 articles | `/knowledge-hub`, `/learn/...` | black |
| Results | `/results` | ivory |
| Visit | `/visit` | cyan |
| 8 service pages | `/personal-training`, `/gym-membership`, `/weight-management`, `/strength-training`, `/nutrition-coaching`, `/womens-health`, `/beginner-fitness`, `/programmes` | |

`404.html` and `privacy.html` complete the set. Picture and model credits are on the privacy page. The figure's licence requires them, so keep them.

## Run it on your computer

Double-clicking `index.html` will not load the 3D models, because browsers block that. Serve the folder:

    npx serve site

## Put it online

**Cloudflare** (where lordsgym.in is now): `npx wrangler deploy` from this folder. If the project on Cloudflare has a different name, change `name` in `wrangler.jsonc` first.

**Netlify**: connect the repository. `netlify.toml` already points at `site`.

`site/_redirects` sends 39 old addresses to the matching new page. The other 8 kept their old address. Keep this file, or old Google results will lead to "page not found".

## Change something

The header, footer and page frame are shared, so pages are written by a small Python script. Edit the script, not `site/*.html`, because the next run overwrites those.

    python tools/pages/build.py

| To change | Edit |
| --- | --- |
| A page, the header or the footer | `tools/pages/build.py` |
| A Knowledge Hub article, or add one | `tools/pages/articles.py` |
| A service page | `tools/pages/services.py` |
| Phone number | search for `6305814045` in `tools/pages/` and at the top of `site/js/site.js` |
| Opening hours | `tools/pages/build.py`, and near the top of `site/js/site.js` (these drive "Open now") |
| Which muscles light up for a condition | the `C` list under "wellness" in `tools/pages/build.py` |
| Colours | the first lines of `:root` in `site/css/site.css` |
| Before and after photos | replace the files in `site/img/`, keeping the names (`t3-before.jpg`, `t3-after.jpg`) |
| Cursors | `python tools/cursors.py` |

When you replace a picture or a model, give it a new file name. Browsers keep pictures for a week and models for a month, so visitors would otherwise see the old one.

## Search

`docs/seo-keyword-map.csv` lists every keyword from the strategy file, the page that covers it, and whether the exact phrase appears. Each page has its own title, description and structured data. `sitemap.xml` is written with the pages; submit it in Google Search Console after launch.

## 3D

The models are in `site/models/`. They load only when they are about to be seen. A still picture stands in until then, and stays if the device cannot show 3D. The plate on the home page is pictures and CSS, not 3D.

`site/vendor/three.min.js` is a cut-down three.js (MIT licence). `tools/three-entry.js` lists what went into it.

## Before launch

- Coach Krishna reads and approves the Wellness page, every article and the food notes.
- Written consent from every member whose photo or words appear.
- Opening hours, membership lengths, fees and joining offers confirmed.
- A Telugu speaker checks the Telugu-English lines.
- A paid Tripo licence for the gold figures on Training, or replacements.
