# HTML Crawling And API Collection

`crawl_html.py` implements a separate bounded HTML crawler. It starts at a public Mozilla review-page URL, parses visible review cards, follows the discovered HTML Next link, and saves review ID, add-on, redacted review text, star rating, source URL, collection time and method to a CSV. User/profile fields and developer responses are excluded. It uses Requests plus Python's standard-library HTMLParser; no additional NLP algorithm or browser automation is introduced.

The crawler checks robots.txt, waits at least one second per request, stays on the same add-on review path, and stops on access challenges, rate limits, unexpected redirects or changed markup. There is no challenge bypass and no silent API fallback. An API response is not counted as HTML scraping. A request to robots.txt alone is not counted as a successful review crawl.

**Measured status:** In the current environment, robots.txt allowed the target review path but the page returned Mozilla's Client Challenge. No real review rows were extracted through HTML. Parser/boundary tests passed with explicitly synthetic fixtures; those fixtures are not training data. The crawler is implemented, but a successful live HTML crawl remains pending. If the same challenge appears on another machine, retain the stopped record and use the existing API; do not claim HTML collection succeeded.

The API remains the source for the delivered trained models and 5–10k-scale corpus. HTML output is a separate collection audit and is never automatically mixed into training. The UI, serving artifacts and reported validation/test results are unchanged. If HTML data is later included in a new training experiment, deduplicate it against API review IDs and normalized review text before splitting and reserve a fresh holdout.

Run the optional cell below after the setup/dependencies cells. Upload the latest complete project ZIP at setup, since that supplies `crawl_html.py`. A successful crawl saves private CSV data in html_reviews; a stopped attempt saves only its status manifest. Do not publish review CSVs or raw HTML.

Command-line alternative:

```bash
python crawl_html.py --addons ublock-origin --pages 2
```

Parser selectors were checked against Mozilla’s public frontend components: [UserReview](https://github.com/mozilla/addons-frontend/blob/master/src/amo/components/UserReview/index.js), [Rating](https://github.com/mozilla/addons-frontend/blob/master/src/amo/components/Rating/index.js), [Paginate](https://github.com/mozilla/addons-frontend/blob/master/src/amo/components/Paginate/index.js). These sources describe markup, not successful extraction from a live page.
