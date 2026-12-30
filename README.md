# Lord's Gym website

42 pages in English and 60 in six other languages, as plain HTML, CSS and JavaScript in `site/`, plus one small server function for the AI assistant in `server/`. No build needed to publish.

| Section | Address | Colours |
| --- | --- | --- |
| Home | `/` | navy |
| Wellness: sugar, thyroid, weight, BP, PCOS, liver, menopause, low muscle | `/wellness` | neon blue and ice |
| Lifestyle: the other 23 hours | `/lifestyle` | mist |
| Training, and the Gen Z tips | `/training` | charcoal |
| The plan, and the thali | `/plan` | gold and sand |
| Knowledge Hub and its 23 articles | `/knowledge-hub`, `/learn/...` | black; the articles are ice, sand, mist or ivory by topic |
| Results | `/results` | ivory |
| Visit | `/visit` | cobalt blue |
| Why a gym, and why Lord's | `/why-lords-gym` | navy |
| 33 questions and answers | `/faq` | mist |
| 8 service pages | `/personal-training`, `/gym-membership`, `/weight-management`, `/strength-training`, `/nutrition-coaching`, `/womens-health`, `/beginner-fitness`, `/programmes` | ice, sand, mist or ivory |

Two colour rules hold the site together. The header and footer are the same ink on every page. Inside a page, every section is a close shade of the same family, never a different colour.

`404.html` and `privacy.html` complete the set. Picture and model credits are on the privacy page. The figure's licence requires them, so keep them.

## Run it on your computer

    npx wrangler dev

Then open the address it prints. This runs the site exactly as Cloudflare will, assistant included. Double-clicking `index.html` also opens the pages, but browsers block the 3D models there and the assistant answers only from the FAQ.

## Put it online

**Cloudflare** (where lordsgym.in is now): `npx wrangler deploy` from this folder. If the project on Cloudflare has a different name, change `name` in `wrangler.jsonc` first.

**Netlify**: connect the repository. `netlify.toml` already points at `site` and at the assistant.

A plain host that only serves files can show the site, but not the AI. For such a host run `python tools/pages/build.py --html` first, which puts `.html` back on the links.

`site/_redirects` sends 39 old addresses to the matching new page. The others kept their old address. Keep this file, or old Google results will lead to "page not found".

`site/_headers` holds the security rules. They allow only this site's own files. If you add Google Analytics, Cloudflare Web Analytics, a map or a video from another site, add its address to `Content-Security-Policy` there, or the browser will block it.

## The opening

The home page opens on black with only the gym's logo: the fist, LORD'S GYM, FITNESS FOR ANYONE and ANYTIME FITNESS around it, then the ribbon "One life. Live fit." The logo then shrinks into the one in the header. A first visitor chooses a language next; the choice is saved in the browser and is not asked again unless that browser's data is cleared.

- It takes about 7 seconds the first time and 4 to 5 after that. A tap, Enter or Escape skips it.
- It plays every time someone arrives on the home page, from Google, a link or by typing the address, and when they reload it. It does not play when they come back to the home page from another page here, and it never plays on the other pages, so people who arrive from Google go straight to the answer.
- The logo is drawn from `tools/pages/logo.json`, traced from the gym's own file. The same drawing is the mark in the header (`site/img/badge.svg`), written by the build. The movement and its timings are in `site/js/intro.js`.
- "Anytime Fitness" is also the registered name of another gym company with clubs in Hyderabad. To drop those two words from the opening and the header mark, set `ANYTIME_FITNESS = False` in `tools/pages/intro.py` and run the build.

## Switch on the AI assistant

The chat works without this: tapped questions are always answered from the FAQ, and typed ones are matched to it. With a key, typed questions go to Claude, which answers in the visitor's language from the same approved facts.

1. Create an account at https://platform.claude.com, add credit, and set a monthly spend limit.
2. Create an API key there. Treat it like a bank card: never paste it into a file in this folder, a chat or GitHub.
3. Cloudflare: `npx wrangler secret put ANTHROPIC_API_KEY`, then paste the key when it asks. Netlify: Site configuration, Environment variables, `ANTHROPIC_API_KEY`.
4. Publish again and ask the chat something that is not in the FAQ.

To try it on your own computer, put `ANTHROPIC_API_KEY=...` in a file called `.dev.vars`. Git ignores that file.

The model is Claude Sonnet 5.6. To change it, edit `CHAT_MODEL` in `wrangler.jsonc` (on Netlify, add an environment variable with that name). One visitor can ask about 10 questions a minute and all visitors together about 60 for each Cloudflare location; the numbers are in `wrangler.jsonc`.

What the assistant may and may not say is written in plain English at the top of `server/assistant.mjs`. What it knows comes from `tools/pages/faq.py`. If someone writes that they want to hurt themselves, the chat gives India's free helpline (Tele-MANAS, 14416) at once, without the AI.

## Languages

English, Hindi, Telugu, Tamil, Urdu, Marathi and Kannada. The translations are saved text, not live machine translation, so they load instantly, cost nothing and Google can read them. They are in `tools/pages/i18n/<code>.json`, English on the left and the translation on the right. Correct one there and run the build.

The ten main pages are translated. The articles, the service pages and the privacy page are in English and say so on the link.

After changing English text, the build lists what needs translating again. `python tools/pages/add_language.py te` writes that list to a file; fill it in and load it with `python tools/pages/add_language.py te that-file.txt`. A new language also needs a line in `i18n.py`, `site/js/lang.js`, `site/js/site.js` and `server/assistant.mjs`, and a typeface in `site/css/lang.css`.

## Change something

The header, footer and page frame are shared, so pages are written by a small Python script. Edit the script, not `site/*.html`, because the next run overwrites those.

    python tools/pages/build.py

| To change | Edit |
| --- | --- |
| A page, the header or the footer | `tools/pages/build.py` |
| The colour of the lit muscles | `site/js/stage3d.js`, the line that starts `vec3 flesh`. The still pictures `site/img/body-*.webp` are photographs of that figure, so they need redoing with it |
| A Knowledge Hub article, or add one | `tools/pages/articles.py` |
| A service page | `tools/pages/services.py` |
| A question or answer, on the FAQ page and in the chat | `tools/pages/faq.py` |
| A translation | `tools/pages/i18n/` |
| Phone number | search for `6305814045` in `tools/pages/` and at the top of `site/js/site.js` |
| Opening hours | `tools/pages/build.py`, and near the top of `site/js/site.js` (these drive "Open now") |
| Which muscles light up for a condition | the `C` list under "wellness" in `tools/pages/build.py` |
| What each Wellness tab says | the same list: why, what is worked out in person, and the coach's question |
| The opening | `tools/pages/intro.py`, `site/js/intro.js` |
| The hours on the Lifestyle page | the `DAY` list under "lifestyle" in `tools/pages/build.py`, pictures `site/img/day-*.webp` |
| Which page is suggested where | `tools/pages/tips.py` |
| The health conditions in the visit form | the `WHICH` list under "visit" in `tools/pages/build.py` |
| Colours | the first lines of `:root` in `site/css/site.css`, and the list of fields under it |
| Before and after photos | replace the files in `site/img/`, keeping the names (`t3-before.jpg`, `t3-after.jpg`) |
| Cursors | `python tools/cursors.py` |

When you replace a picture or a model, give it a new file name. Browsers keep pictures for a week and models for a month, so visitors would otherwise see the old one.

## Search

`docs/seo-keyword-map.csv` lists every keyword from the strategy file, the page that covers it, and whether the exact phrase appears. Each page has its own title, description and structured data. `sitemap.xml` is written with the pages; submit it in Google Search Console after launch.

`python tools/crawl.py` checks the running site the way Screaming Frog does: broken links, redirects, titles, descriptions, headings, language tags, image sizes, structured data and the sitemap. Run it after every change. After launch: `python tools/crawl.py https://lordsgym.in`.

## Answers from AI (Google AI Overviews, ChatGPT, Perplexity)

These read the same pages as search engines, so the work is mostly the same: pages they may read, plain answers, the same facts everywhere. On this site that is done: questions with short answers on `/faq` and every article, sources under the health articles, and `robots.txt` naming the AI search crawlers. After launch:

- Open https://lordsgym.in/robots.txt. Cloudflare adds its own lines at the top. `OAI-SearchBot`, `PerplexityBot` and `Googlebot` must not be under a `Disallow: /`. The switches are in the Cloudflare dashboard under Security, Settings: keep Search and Agent on Allow.
- Keep the Google Business Profile complete, and the name, address, phone and hours identical there, here and on every listing.
- Watch the "Generative AI performance" report in Google Search Console.

## The suggestion card

After about seven seconds and some scrolling, a small card suggests one other page that fits the one being read. It leaves after ten seconds, or with its X. A page already opened in this visit is not suggested, and someone who closes the card twice does not see it again in that visit.

## 3D

The models are in `site/models/`. They load only when they are about to be seen. A still picture stands in until then, and stays if the device cannot show 3D. The plate on the home page is pictures and CSS, not 3D.

`site/vendor/three.min.js` is a cut-down three.js (MIT licence). `tools/three-entry.js` lists what went into it.

## Before launch

- Coach Krishna reads and approves the Wellness page, every article and the food notes.
- The gym confirms with a trademark lawyer that it may keep using the words "Anytime Fitness".
- Written consent from every member whose photo or words appear.
- The address on the Google Business Profile matches the website: Road No. 1, Sai Nagar, Alkapuri.
- Opening hours, membership lengths, fees and joining offers confirmed.
- A native speaker of each language reads its pages, the health lines first.
- The gym confirms two lines it has not seen before: under-18s come with a parent, and members who miss a week get a message.
- A paid Tripo licence for the gold figures on Training, or replacements.
