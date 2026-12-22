# Lord's Gym website

Six pages of plain HTML, CSS and JavaScript. There is no build step and nothing to install.

| Page | File | Colour |
| --- | --- | --- |
| Home | `site/index.html` | navy |
| Wellness (sugar, thyroid, weight, BP, PCOS, liver, menopause) | `site/wellness.html` | magenta |
| Training | `site/training.html` | charcoal |
| The plan (Assess, Plan, Train, Track, Improve, and the thali) | `site/plan.html` | gold |
| Results | `site/results.html` | ivory |
| Visit | `site/visit.html` | cyan |

`404.html` and `privacy.html` complete the set.

## Run it on your computer

Double-clicking `index.html` will not load the 3D models, because browsers block that. Serve the folder:

    npx serve site

## Put it online

**Cloudflare** (where lordsgym.in is now): `npx wrangler deploy` from this folder. `wrangler.jsonc` is ready.
If the project on Cloudflare has a different name, change `name` in that file first.

**Netlify**: connect the repository. `netlify.toml` already points at `site`.

`site/_redirects` sends 47 addresses from the old website to the matching new page. Keep it, or the old Google results will lead to "page not found".

## Change something

| To change | Edit |
| --- | --- |
| Text | the page's `.html` file |
| Phone number | search for `6305814045` in every `.html` file and at the top of `site/js/site.js` |
| Opening hours | `site/visit.html`, and the hours near the top of `site/js/site.js` (they drive "Open now") |
| Colours | the first lines of `:root` in `site/css/site.css` |
| Before and after photos | replace the files in `site/img/`, keeping the names (`t3-before.jpg`, `t3-after.jpg`) |
| Cursors | `tools/cursors.py`, then `python tools/cursors.py` |

The header and footer are repeated in every page. A change there must be made in all eight files.

## How the page path works

Each page ends with a barbell in the next page's colour. Opening a page loads its plate on the bar, and the plates are remembered until the tab is closed. A visitor who skips pages sees the missing plates at the end of Visit and can tap them. This is kept in the visitor's own browser and nothing is sent anywhere.

## 3D

The models are in `site/models/`. They load only when they are about to be seen. A still picture stands in until then, and stays if the device cannot show 3D. Below the fold nothing is drawn while off screen.

`site/vendor/three.min.js` is a cut-down three.js (MIT licence). `tools/three-entry.js` lists what went into it.

## Before launch

- Coach Krishna reads and approves every line on the Wellness page.
- Written consent from every member whose photo or words appear.
- Opening hours confirmed.
- A paid Tripo licence for the gold figures, or replacements.
- The words "ANYTIME FITNESS" removed from the logo artwork. That is another company's trademark.
