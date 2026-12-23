"""Small, robots-aware crawl of public Mozilla review HTML, separate from the API."""
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.robotparser import RobotFileParser
import argparse
import hashlib
import json
import re
import time
import pandas as pd
import requests

ORIGIN = 'https://addons.mozilla.org'
USER_AGENT = 'PrivyLensCourseProject/1.0'
COLUMNS = ['Review ID', 'Extension', 'Review Text', 'Rating', 'Version',
           'Source URL', 'Collected UTC', 'Collection Method']


class CrawlStopped(RuntimeError):
    """No successful crawl is claimed for blocked or unrecognized pages."""


class Node:
    def __init__(self, tag='', attrs=(), parent=None):
        self.tag, self.attrs, self.parent = tag, dict(attrs), parent
        self.children = []

    def has_class(self, name):
        return name in self.attrs.get('class', '').split()

    def walk(self):
        yield self
        for child in self.children:
            if isinstance(child, Node):
                yield from child.walk()

    def text(self):
        return ''.join(child.text() if isinstance(child, Node) else child
                       for child in self.children)


class PageParser(HTMLParser):
    VOID = {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node()
        self.current = self.root

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs, self.current)
        self.current.children.append(node)
        if tag == 'br':
            node.children.append('\n')
        if tag not in self.VOID:
            self.current = node

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in self.VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        node = self.current
        while node.parent is not None:
            if node.tag == tag:
                self.current = node.parent
                break
            node = node.parent

    def handle_data(self, data):
        self.current.children.append(data)


def validate_url(url, addon):
    parsed = urlsplit(url)
    prefix = f'/en-US/firefox/addon/{addon}/reviews/'
    if parsed.scheme != 'https' or parsed.netloc != 'addons.mozilla.org' or not parsed.path.startswith(prefix):
        raise CrawlStopped('Pagination left the approved Mozilla review path.')
    return url


def parse_reviews(document, page_url, addon):
    """Read visible review cards and HTML next links; never use embedded API JSON."""
    validate_url(page_url, addon)
    if re.search(r'<title[^>]*>\s*(Client Challenge|Access Denied)', document, re.I) or '/_fs-ch-' in document:
        raise CrawlStopped('Mozilla returned an access challenge; no bypass or API fallback was attempted.')
    parser = PageParser(); parser.feed(document)
    nodes = list(parser.root.walk())
    cards = [node for node in nodes if node.has_class('UserReview')]
    if not cards:
        raise CrawlStopped('No recognized review cards. The page layout may have changed or access may be blocked.')
    rows = []
    stamp = datetime.now(timezone.utc).isoformat()
    for card in cards:
        ancestors = []; parent = card.parent
        while parent is not None:
            ancestors.append(parent); parent = parent.parent
        if any(node.has_class('AddonReviewCard-reply') for node in ancestors):
            continue
        descendants = list(card.walk())
        body = next((node for node in descendants if node.has_class('UserReview-body')), None)
        if body is not None:
            body = next((node for node in body.walk() if node.has_class('ShowMoreCard-contents')), body)
        rating = next((re.search(r'Rated\s+([1-5])(?:\.0)?\s+out of 5', node.attrs.get('title', ''))
                       for node in descendants if node.has_class('Rating')), None)
        if body is None or not body.text().strip():
            continue  # Rating-only cards have no textual sample.
        if rating is None:
            raise CrawlStopped('A written review has no recognized rating; refusing to invent its label.')
        review_id = None; source_url = None
        for node in descendants:
            href = node.attrs.get('href', '')
            match = re.search(r'/reviews/(\d+)/?(?:[?#]|$)', href)
            if match:
                source_url = validate_url(urljoin(page_url, href), addon)
                review_id = int(match.group(1)); break
        if review_id is None:
            raise CrawlStopped('A written review has no recognized permalink; refusing to invent its ID.')
        text = re.sub(r'[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}|https?://\S+', ' ', body.text())
        text = re.sub(r'\s+', ' ', text).strip()
        if text:
            rows.append(dict(zip(COLUMNS, [review_id, addon, text, int(rating.group(1)),
                                          None, source_url, stamp, 'HTML'])))
    next_url = None
    for node in nodes:
        if node.tag == 'a' and node.has_class('Paginate-item--next') and node.attrs.get('href'):
            next_url = validate_url(urljoin(page_url, node.attrs['href']), addon)
            break
    return rows, next_url


def _get(session, url, delay):
    time.sleep(delay)
    response = session.get(url, timeout=30, allow_redirects=False)
    if response.is_redirect:
        raise CrawlStopped('Unexpected redirect. Inspect the source URL before crawling again.')
    if response.status_code in (403, 429):
        raise CrawlStopped(f'HTTP {response.status_code}: crawling stopped; respect access/rate limits.')
    response.raise_for_status()
    return response


def crawl(addons=('ublock-origin',), max_pages=2, folder='html_reviews', delay=1.0):
    """Bounded discovery from review-page seeds, then follow discovered HTML next links.

    CSV is committed only if the whole requested crawl succeeds. On failure the
    status manifest records the blocker and no new review CSV is published.
    """
    if not addons or any(not re.fullmatch(r'[a-z0-9-]+', name) for name in addons):
        raise ValueError('Use Mozilla add-on slugs.')
    if not 1 <= max_pages <= 20 or delay < 1:
        raise ValueError('Use 1–20 pages per add-on and at least one second between requests.')
    folder = Path(folder); folder.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    manifest = {'started_utc': stamp, 'method': 'HTML', 'status': 'running',
                'max_pages_per_addon': max_pages, 'pages': [], 'review_count': 0,
                'note': 'Separate collection audit; never added automatically to fitted-model training.'}
    status_path = folder / f'crawl_{stamp}.json'
    session = requests.Session(); session.headers['User-Agent'] = USER_AGENT
    try:
        robot_response = _get(session, ORIGIN + '/robots.txt', delay)
        if not robot_response.text.lstrip().startswith(('#', 'User-agent:', 'user-agent:')):
            raise CrawlStopped('robots.txt was not recognized; refusing to crawl.')
        policy = RobotFileParser(); policy.parse(robot_response.text.splitlines())
        manifest['robots_sha256'] = hashlib.sha256(robot_response.content).hexdigest()
        crawl_delay = policy.crawl_delay(USER_AGENT) or policy.crawl_delay('*') or 0
        wait = max(delay, crawl_delay)
        rows = []
        for addon in addons:
            url = f'{ORIGIN}/en-US/firefox/addon/{addon}/reviews/'
            visited = set()
            for _ in range(max_pages):
                validate_url(url, addon)
                if url in visited:
                    raise CrawlStopped('Repeated HTML pagination link.')
                if not policy.can_fetch(USER_AGENT, url):
                    raise CrawlStopped('robots.txt disallows the requested review page.')
                visited.add(url)
                response = _get(session, url, wait)
                if 'text/html' not in response.headers.get('Content-Type', '').lower():
                    raise CrawlStopped('Expected HTML, not an API response or other content.')
                page_rows, next_url = parse_reviews(response.text, url, addon)
                rows.extend(page_rows)
                manifest['pages'].append({'url': url, 'written_reviews': len(page_rows),
                                          'sha256': hashlib.sha256(response.content).hexdigest()})
                if not next_url:
                    break
                url = next_url
        frame = pd.DataFrame(rows, columns=COLUMNS).drop_duplicates('Review ID')
        if frame.empty:
            raise CrawlStopped('No written reviews extracted; no successful crawl is claimed.')
        csv_path = folder / f'reviews_{stamp}.local.csv'
        frame.to_csv(csv_path, index=False)
        manifest.update(status='complete', review_count=len(frame), csv_file=csv_path.name)
        return frame, manifest
    except Exception as exc:
        manifest.update(status='stopped', reason=str(exc))
        raise
    finally:
        session.close()
        status_path.write_text(json.dumps(manifest, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--addons', nargs='+', default=['ublock-origin'])
    parser.add_argument('--pages', type=int, default=2)
    parser.add_argument('--folder', default='html_reviews')
    args = parser.parse_args()
    frame, report = crawl(tuple(args.addons), args.pages, args.folder)
    print('HTML pages:', len(report['pages']), 'Written reviews:', len(frame))
