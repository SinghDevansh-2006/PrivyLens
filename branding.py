"""One local, original vector mark reused everywhere. No external logo requests."""
from pathlib import Path
import base64
LOGO_SVG = (Path(__file__).resolve().parent/'assets/privylens-mark.svg').read_text()
LOGO_URL = 'data:image/svg+xml;base64,' + base64.b64encode(LOGO_SVG.encode()).decode()
SIDEBAR_HTML = f'<div class="sidebar-brand"><img src="{LOGO_URL}" alt=""><span>PrivyLens</span></div>'
