"""Session-local yellow appearances; changing colors never affects model artifacts."""
from branding import LOGO_URL

PALETTES = {
    "Light": dict(background="#fffdf0", sidebar="#fff3cf", surface="#fff9e7", header="#fff0be",
                  text="#302b1f", muted="#665c40", border="#decea0", accent="#806018", on_accent="#ffffff",
                  positive="#365b40", negative="#8b5148", dots="#b28b2240"),
    "Dark": dict(background="#171914", sidebar="#1e211a", surface="#24281f", header="#1c1f18",
                 text="#fff7df", muted="#e0d4b5", border="#454936", accent="#f2cf58", on_accent="#231d0c",
                 positive="#98cf9f", negative="#f0a394", dots="#edc75835"),
}


def theme_css(p, mode):
    variables = ";".join(f"--pl-{key.replace('_', '-')}:{value}" for key, value in p.items())
    return f'''<style>
:root{{{variables};color-scheme:{mode.lower()}}}
html,body,.stApp,[data-testid="stAppViewContainer"],.main{{background:var(--pl-background);color:var(--pl-text)}}
[data-testid="stHeader"]{{background:var(--pl-background);color:var(--pl-text)}}
[data-testid="stSidebar"]{{background:var(--pl-sidebar);border-right:1px solid var(--pl-border)}}
[data-testid="stSidebar"] *,[data-testid="stMarkdownContainer"],h1,h2,h3,label,[data-testid="stMetricValue"],.stTabs button{{color:var(--pl-text)}}
[data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] *,[data-testid="stMetricLabel"],[data-testid="stMetricLabel"] *{{color:var(--pl-muted)}}
a,[data-testid="stSidebar"] a{{color:var(--pl-accent)}}
[data-testid="stMetric"],.stTabs [role="tablist"]{{border-color:var(--pl-border)}}
.stTabs [aria-selected="true"]{{color:var(--pl-accent)}}
.stTabs [data-baseweb="tab-highlight"]{{background:var(--pl-accent)}}
.stTextArea textarea,[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="select"]>div{{background:var(--pl-surface);color:var(--pl-text);border-color:var(--pl-border)}}
.stTextArea textarea{{caret-color:var(--pl-accent)}}
.stTextArea textarea::placeholder{{color:var(--pl-muted);opacity:1}}
[role="listbox"],[data-baseweb="popover"],[role="option"]{{background:var(--pl-surface);color:var(--pl-text)}}
.stButton button{{background:var(--pl-surface);color:var(--pl-text);border-color:var(--pl-border)}}
.stButton button[kind="primary"]{{background:var(--pl-accent);border-color:var(--pl-accent);color:var(--pl-on-accent)}}
.stButton button[kind="primary"] *{{color:var(--pl-on-accent)}}
.stButton button:hover{{filter:brightness(1.08)}}
.result{{background:var(--pl-surface);border-color:var(--pl-border);color:var(--pl-text)}}
.processed-text{{background:var(--pl-surface);color:var(--pl-text);border:1px solid var(--pl-border);border-radius:6px;padding:14px;font:13px/1.65 ui-monospace,SFMono-Regular,Menlo,monospace;white-space:pre-wrap;overflow-wrap:anywhere}}
[data-testid="stExpander"] summary,[data-testid="stExpander"] summary *,[data-testid="stText"], [data-testid="stText"] pre{{color:var(--pl-text)}}
[data-testid="stExpander"] summary{{background:var(--pl-surface)}}
[data-testid="stExpander"], [data-testid="stCode"], [data-testid="stCodeBlock"],pre,code{{background:var(--pl-surface);color:var(--pl-text);border-color:var(--pl-border)}}
.review-header{{background:var(--pl-header);border:1px solid var(--pl-border);border-radius:8px;padding:28px 30px;margin-bottom:22px}}
.review-header .brand{{font-size:12px;letter-spacing:2px;font-weight:650;color:var(--pl-text)}}
.review-header h1{{font-family:Georgia,serif;font-weight:400;font-size:38px;letter-spacing:-1px;margin:20px 0 12px;color:var(--pl-text)}}
.review-header p{{font-size:14px;line-height:1.6;color:var(--pl-muted);margin:0}}
@media(max-width:520px){{.review-header{{padding:23px}}.review-header h1{{font-size:29px}}}}
.table-scroll{{width:100%;max-height:420px;overflow:auto;border:1px solid var(--pl-border);border-radius:7px;background:var(--pl-surface);margin:8px 0 16px}}
.review-table{{border-collapse:separate;border-spacing:0;width:100%;font-size:13px;color:var(--pl-text);background:var(--pl-surface)}}
.review-table th,.review-table td{{padding:11px 14px;text-align:left;border:0;border-bottom:1px solid var(--pl-border);color:var(--pl-text);white-space:nowrap}}
.review-table thead th{{position:sticky;top:0;z-index:1;background:var(--pl-header);font-weight:600}}
.review-table tbody th{{font-weight:500;background:var(--pl-surface)}}
.review-table tbody tr:last-child td,.review-table tbody tr:last-child th{{border-bottom:0}}
.review-table tbody tr:hover td{{background:var(--pl-header)}}
[data-testid="stDownloadButton"] button{{background:var(--pl-surface);color:var(--pl-text);border-color:var(--pl-border)}}
[role="tooltip"],[role="menu"],[role="menuitem"]{{background:var(--pl-surface);color:var(--pl-text)}}
[data-testid="stTooltipIcon"] svg,[data-testid="stTooltipHoverTarget"] svg{{color:var(--pl-muted)}}
[data-testid="stAlert"] p,[data-testid="stAlert"] svg{{color:var(--pl-text)}}
[data-testid="stProgress"] [role="progressbar"]{{background:var(--pl-border)}}
[data-testid="stRadio"] label{{color:var(--pl-text)}}
[data-testid="stAlert"]{{background:var(--pl-surface);color:var(--pl-text)}}
.intro-skip-input{{position:fixed;opacity:0;width:1px;height:1px}}
.intro-backdrop{{position:fixed;inset:0;z-index:10000;display:grid;place-items:center;background:var(--pl-background);color:var(--pl-text);animation:none}}
#skip-privylens-intro:checked+.intro-backdrop{{display:none}}
.intro-content{{position:relative;text-align:center;width:min(90vw,620px);padding:140px 20px}}
.intro-content h1{{font:750 clamp(42px,7vw,72px)/1.15 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;color:var(--pl-text);margin:0 0 18px}}
.intro-content p{{color:var(--pl-muted);font-size:14px}}
.intro-emojis span{{position:absolute;font-size:34px}}
.intro-emojis span:nth-child(1){{left:14%;top:10%}}.intro-emojis span:nth-child(2){{right:14%;top:10%}}
.intro-emojis span:nth-child(3){{left:2%;top:43%}}.intro-emojis span:nth-child(4){{right:2%;top:43%}}
.intro-emojis span:nth-child(5){{left:20%;bottom:7%}}.intro-emojis span:nth-child(6){{right:20%;bottom:7%}}
.intro-skip{{position:absolute;top:24px;right:28px;color:var(--pl-accent);cursor:pointer;font-size:13px}}
.intro-skip-input:focus-visible+.intro-backdrop .intro-skip{{outline:3px solid var(--pl-accent);outline-offset:5px}}
@keyframes intro-reveal{{0%,78%{{opacity:1;visibility:visible}}100%{{opacity:0;visibility:hidden;pointer-events:none}}}}
@media(prefers-reduced-motion:reduce){{.intro-backdrop{{animation:none!important}}}}
.block-container{{max-width:1280px;padding-top:2.25rem}}
[data-testid="stSidebar"]{{border-right:1px solid var(--pl-border)}}
[data-testid="stSidebar"] h3{{font-size:23px;font-weight:700!important;letter-spacing:-.7px}}
[data-testid="stMarkdownContainer"] p{{line-height:1.6}}
[data-testid="stCaptionContainer"] p{{font-size:14px;line-height:1.6}}
.workspace-header{{display:flex;align-items:center;justify-content:space-between;gap:20px;padding:0 0 27px;margin-bottom:22px;border-bottom:1px solid var(--pl-border)}}
.workspace-brand{{display:flex;align-items:center;gap:14px}}
.brand-mark{{display:grid;place-items:center;width:48px;height:48px;background:var(--pl-accent);color:var(--pl-on-accent);font-size:28px;font-weight:800;border-radius:14px}}
.workspace-header h1{{margin:0;padding:0;font-size:30px;font-weight:750;letter-spacing:-1px;line-height:1.15;color:var(--pl-text)}}
.workspace-header p{{margin:5px 0 0;font-size:14px;color:var(--pl-muted)}}

[data-testid="stMetric"]{{background:var(--pl-surface);border:1px solid var(--pl-border);border-radius:13px;padding:17px 18px}}
[data-testid="stMetricValue"]{{font-size:29px;letter-spacing:-.7px;font-weight:650}}
[data-testid="stMetricLabel"]{{font-size:14px}}
.stTabs [role="tablist"]{{gap:6px;background:var(--pl-surface);border:1px solid var(--pl-border);padding:5px;border-radius:12px;height:auto;margin:18px 0 24px}}
.stTabs [role="tab"]{{border-radius:8px;padding:10px 18px;height:42px;white-space:nowrap;font-size:14px;font-weight:550}}
.stTabs [aria-selected="true"]{{background:var(--pl-accent);color:var(--pl-on-accent)}}
.stTabs [aria-selected="true"] *{{color:var(--pl-on-accent)}}
.stTabs [data-baseweb="tab-highlight"],.stTabs [data-baseweb="tab-border"]{{display:none}}
.stTextArea textarea{{font-size:16px!important;line-height:1.65!important;padding:16px;border-radius:12px}}
.stTextArea [data-baseweb="base-input"]{{border-radius:12px}}
.stButton button,.stDownloadButton button{{border-radius:10px;min-height:46px;font-size:15px;font-weight:650}}
.result{{padding:26px;border-radius:14px;min-height:210px;border-width:1px;border-style:solid}}
.result h2{{font:700 38px/1.15 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;letter-spacing:-1px;margin:18px 0 12px}}
.result .result-face{{font-size:30px}}
.result .result-topline{{display:flex;align-items:center;justify-content:space-between;gap:10px;font-size:14px;color:var(--pl-muted)}}
.result p{{font-size:14px;color:var(--pl-muted)}}
.empty-result{{min-height:272px;border:1px dashed var(--pl-border);border-radius:14px;padding:28px;background:var(--pl-surface);display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center}}
.empty-result .empty-symbol{{font-size:40px;color:var(--pl-accent);margin-bottom:14px}}
.empty-result h3{{font-size:20px;margin:0 0 10px;color:var(--pl-text)}}
.empty-result p{{font-size:14px;max-width:240px;margin:0;color:var(--pl-muted)}}
.score-row{{margin:17px 0}}
.score-label{{display:flex;justify-content:space-between;font-size:14px;color:var(--pl-text);margin-bottom:8px}}
.score-label strong{{font-variant-numeric:tabular-nums;font-weight:600}}
.score-track{{height:7px;border-radius:7px;background:var(--pl-border);overflow:hidden}}
.score-track span{{display:block;height:100%;border-radius:7px}}
.table-scroll{{border-radius:12px}}
.review-table{{font-size:14px;font-variant-numeric:tabular-nums}}
.review-table th,.review-table td{{padding:13px 16px}}
[data-testid="stExpander"]{{border-radius:10px}}
[data-testid="stAlert"]{{border:1px solid var(--pl-border);border-left:3px solid var(--pl-accent);border-radius:10px}}
@media(max-width:700px){{.workspace-header{{align-items:flex-start}}.workspace-header h1{{font-size:25px}}.brand-mark{{width:41px;height:41px}}.stTabs [role="tab"]{{padding:9px 11px}}}}
.sidebar-brand{{display:flex;align-items:center;gap:10px;padding:2px 0 24px}}
.sidebar-brand img{{width:42px;height:42px;object-fit:contain}}
.sidebar-brand span{{font:700 27px/1.1 Georgia,serif;letter-spacing:-.6px;color:var(--pl-text)}}
.workspace-logo{{width:56px;height:56px;object-fit:contain}}
.workspace-header h1{{font:700 34px/1.1 Georgia,serif;letter-spacing:-.8px}}
.intro-backdrop{{background:radial-gradient(ellipse at center,var(--pl-header),var(--pl-background) 72%)}}
.intro-content{{width:min(92vw,820px);padding:0;text-align:center}}
.intro-logo{{display:block;width:150px;height:150px;object-fit:contain;margin:0 auto 24px}}
.intro-name-row{{display:grid;grid-template-columns:90px auto 90px;align-items:center;justify-content:center;gap:18px}}
.intro-content h1{{font:700 clamp(42px,7vw,76px)/1.12 Georgia,serif;letter-spacing:-2px;margin:0;color:var(--pl-text)}}
.intro-content p{{font-size:16px;line-height:1.6;margin:22px 0 0;color:var(--pl-muted)}}
.intro-faces{{position:relative;width:90px;height:98px}}
.intro-faces span{{position:absolute;font-size:36px;line-height:1}}
.intro-faces span:nth-child(1){{left:31px;top:0}}.intro-faces span:nth-child(2){{left:0;top:31px}}.intro-faces span:nth-child(3){{left:35px;top:60px}}
.intro-faces.sad{{transform:scaleX(-1)}}.intro-faces.sad span{{transform:scaleX(-1)}}
@media(max-width:570px){{.intro-name-row{{grid-template-columns:46px auto 46px;gap:10px}}.intro-faces{{width:46px;height:72px}}.intro-faces span{{font-size:25px}}.intro-faces span:nth-child(1){{left:18px}}.intro-faces span:nth-child(2){{left:0;top:24px}}.intro-faces span:nth-child(3){{left:20px;top:48px}}.intro-logo{{width:126px;height:126px}}.intro-content h1{{font-size:clamp(34px,8.5vw,46px);letter-spacing:-1.5px}}.intro-content p{{font-size:14px}}}}
@media(max-width:600px){{.stTabs [role="tablist"]{{flex-wrap:wrap}}.stTabs [role="tab"]{{flex:1 1 40%;justify-content:center}}}}
button:focus-visible,a:focus-visible,textarea:focus-visible{{outline:3px solid var(--pl-accent)!important;outline-offset:2px}}
</style>'''


HEADER_HTML = f"""<header class="workspace-header"><div class="workspace-brand"><img class="workspace-logo" src="{LOGO_URL}" alt=""><div><h1>PrivyLens</h1><p>Review Sentiment</p></div></div></header>"""

INTRO_HTML = f"""<input type="checkbox" id="skip-privylens-intro" class="intro-skip-input" aria-label="Skip introduction"><section class="intro-backdrop" aria-label="Welcome to PrivyLens"><label class="intro-skip" for="skip-privylens-intro">Skip Intro</label><div class="intro-content"><img class="intro-logo" src="{LOGO_URL}" alt="PrivyLens fox and lens"><div class="intro-name-row"><div class="intro-faces happy" aria-hidden="true"><span>😊</span><span>😄</span><span>😍</span></div><h1>PrivyLens</h1><div class="intro-faces sad" aria-hidden="true"><span>😟</span><span>😔</span><span>😢</span></div></div><p>Mozilla Extension Reviews · Sentiment Analysis</p></div></section>"""

INTRO_EXIT_CSS = """<style>.intro-backdrop{animation:intro-reveal .55s .8s forwards}.intro-skip-input{animation:intro-input-hide 1.35s forwards}@keyframes intro-input-hide{to{visibility:hidden}}@media(prefers-reduced-motion:reduce){.intro-backdrop,.intro-skip-input{display:none!important}}</style>"""
