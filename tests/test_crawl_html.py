"""Crawler checks use synthetic HTML, never fabricated dataset observations."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch, Mock
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from crawl_html import CrawlStopped, parse_reviews, crawl

URL = 'https://addons.mozilla.org/en-US/firefox/addon/ublock-origin/reviews/'
CARD = '''<div class="UserReview"><div class="UserReview-byLine">
<div class="Rating" title="Rated 2 out of 5"></div><a href="/en-US/firefox/user/123/">Profile not collected</a>
<a href="/en-US/firefox/addon/ublock-origin/reviews/17/">Yesterday</a></div>
<div class="UserReview-body"><div class="ShowMoreCard-contents"><div>Broken &amp; slow.<br>Contact test@example.com https://example.org</div></div><a>Read more</a></div></div>'''

class CrawlTests(unittest.TestCase):
    def test_visible_body_rating_permalink_and_next(self):
        rows, next_url = parse_reviews(CARD + '<a class="Paginate-item--next" href="?page=2">Next</a>', URL, 'ublock-origin')
        self.assertEqual(next_url, URL + '?page=2')
        self.assertEqual(rows[0]['Review ID'], 17)
        self.assertEqual(rows[0]['Rating'], 2)
        self.assertEqual(rows[0]['Review Text'], 'Broken & slow. Contact')
        self.assertNotIn('Profile', str(rows))
        self.assertNotIn('Read more', str(rows))
        self.assertEqual(rows[0]['Collection Method'], 'HTML')

    def test_scope_escape_rejected(self):
        for href in ['https://example.org/?page=2', '/en-US/firefox/user/123/']:
            with self.assertRaises(CrawlStopped):
                parse_reviews(CARD + f'<a class="Paginate-item--next" href="{href}">Next</a>', URL, 'ublock-origin')

    def test_challenge_and_missing_rating_stop(self):
        for doc in ['<title>Client Challenge</title>', CARD.replace('Rated 2 out of 5','Unknown rating')]:
            with self.assertRaises(CrawlStopped):parse_reviews(doc, URL, 'ublock-origin')

    def test_developer_reply_and_rating_only_excluded(self):
        doc = CARD + '<div class="AddonReviewCard-reply">' + CARD + '</div><div class="UserReview"><div class="UserReview-body"></div></div>'
        rows, _ = parse_reviews(doc, URL, 'ublock-origin')
        self.assertEqual(len(rows), 1)

    def test_blocked_attempt_records_status_without_csv(self):
        robots = Mock(text='User-agent: *\nAllow: /', content=b'User-agent: *\nAllow: /')
        challenge = Mock(text='<title>Client Challenge</title>', headers={'Content-Type':'text/html'})
        with tempfile.TemporaryDirectory() as folder, patch('crawl_html._get', side_effect=[robots, challenge]):
            with self.assertRaises(CrawlStopped):crawl(folder=folder)
            files=list(Path(folder).iterdir())
            self.assertEqual(len(files), 1)
            report=json.loads(files[0].read_text())
            self.assertEqual(report['status'], 'stopped')
            self.assertEqual(report['review_count'], 0)

    def test_disallowed_robots_never_requests_review_page(self):
        robots=Mock(text='User-agent: *\nDisallow: /',content=b'User-agent: *\nDisallow: /')
        with tempfile.TemporaryDirectory() as folder, patch('crawl_html._get', return_value=robots) as get:
            with self.assertRaises(CrawlStopped):crawl(folder=folder)
            self.assertEqual(get.call_count, 1)

if __name__ == '__main__':unittest.main()
