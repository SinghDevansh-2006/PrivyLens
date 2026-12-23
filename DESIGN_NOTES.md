# Design notes

The UI offers two yellow appearances. Light uses sunshine (#fffdf0), a pale yellow sidebar/header and dark brown text. Dark uses warm charcoal (#171914), olive-charcoal surfaces, cream text and soft gold (#f2cf58) accents. Input fields, result cards, static header, charts and table cells follow the selected appearance. Sentiment colors stay green/coral with brighter values in Dark. Theme changes are local to the visitor session and do not reload or modify fitted models. It favors plain labels, a short introduction and a small number of informative statistics.

The page and header stay still. Only a completed classification can create the viewport-wide emoji layer, including over the sidebar. It is pointer-transparent and hidden from assistive technology. There are 56 happy or sad emoji elements per result, each crossing the viewport in 2.8–4.2 seconds, with staggered starts up to 0.9 seconds, varied sideways drift and rotation. The overlay clears in about five seconds. “Emoji reactions” and reduced-motion preferences can disable it. There is no canvas, background animation, confetti effect, flashing, sound or autoplay media. The header uses the project name without the former “Field Notes” wording.

The user supplied these references:

- [Amirul Islam — Restaurant Automation Dashboard / Customer Sentiment Analysis](https://dribbble.com/shots/26375457-Restaurant-Automation-Dashboard-Customer-Sentiment-Analysis)
- [Sourav Aich — Artificial intelligence sentiment analysis dashboard](https://dribbble.com/shots/14102879-Artificial-intelligence-sentiment-analysis-dashboard)
- [Product Analytics / Review Insights Dashboard](https://dribbble.com/shots/27645260-Product-Analytics-Review-Insights-Dashboard-Design)

The first two public page descriptions/palettes were accessible, but their full-size artwork did not load in the research tool. The third page was inaccessible. The general dashboard direction informs this original implementation; no claim is made to have visually inspected every reference or to reproduce its layout. No reference artwork, icons or assets are bundled.

The current interface is built in the existing Streamlit project with the local-site design workflow: a compact branded header, semantic tables with sticky themed headers, readable controls and complete Light/Dark surface colors. The welcome screen is a separate first render pass; the sidebar is neither constructed nor displayed during it. Its fixed overlay centers the full brand composition in the browser viewport. The original local fox-and-lens SVG in assets/privylens-mark.svg is reused in the sidebar, header and favicon. Happy/sad emoji clusters follow the supplied welcome reference; post-classification reactions use the corresponding faces. The introductory page does not claim to be an official Mozilla product.

The final copy cleanup removes the Mozilla Add-ons header badge, the generic empty-state ornament, duplicate model captions and repetitive explanatory text. Detailed evaluation provenance remains under Training details, and source/privacy information remains under About. The reference-inspired welcome and requested emoji reactions are preserved.
