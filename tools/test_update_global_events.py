"""Offline checks for the publisher event refresh."""
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from update_global_events import HOME, EVENTS, NOTICES, board, promo_paths, snapshot, publish

CAMPAIGN = '/event/2026/20261207_M2rchAntYF1N/'
NEW = '/event/2027/20270103_EventTest/'
BASE = '<a href="' + EVENTS + '">events</a>'
PROMO_HTML = BASE + f"""
<a href="{CAMPAIGN}main_2.gs">part 2</a>
<img onclick="event_Move('{CAMPAIGN}intro.gs')">
<a href="{CAMPAIGN}main.gs">main</a>
<!-- <a href="{NEW}main_1.gs">unpublished</a> -->
<a href="https://other.example{NEW}main_1.gs">external</a>
<a href="{NEW}main_1.gs?x=1">unexpected query</a>
"""
INTRO = '<title>Merchant&#39;s Beginning</title><a href="main_1.gs">Play</a>'
RULES = '<li>Event rewards can be claimed until 23:59:59 on February 07, 2027.</li>'


def row(uid, title, dates):
    return f'''<tr onclick="showContent({uid})">
      <td><font class="news">{escape(title)}</a><img></td><td>&nbsp;</td><td>{dates}</td><td></td><td>50</td>
    </tr>'''


class GlobalEventsTests(unittest.TestCase):
    def fixture(self, homepage=PROMO_HTML):
        responses = {
            HOME: homepage,
            EVENTS: row(150, "Where Memories Linger", "26.08.20 ~ 26.09.23"),
            NOTICES: row(10, "Maintenance Notice", "Nov 20. 2026") + row(11, "Exp Boost Event", "Nov 19. 2026") +
                     row(12, "Event Winner Notice", "Sep 05. 2026"),
            HOME.rstrip('/') + CAMPAIGN + 'intro.gs': INTRO,
            HOME.rstrip('/') + CAMPAIGN + 'main_1.gs': RULES,
            HOME.rstrip('/') + NEW + 'main.gs': '<title>New test event</title>'
        }
        return responses.__getitem__

    def test_official_home_and_claim_deadline(self):
        s = snapshot(self.fixture())
        self.assertEqual(len(s['highlights']), 1)
        self.assertEqual(s['highlights'][0]['title'], "Merchant's Beginning")
        self.assertEqual(s['highlights'][0]['claimBy'], '2027-02-07T23:59:59')
        self.assertNotIn('end', s['highlights'][0])
        self.assertEqual(s['archive'][0]['end'], '2026-09-23')
        self.assertEqual(s['archive'][0]['url'], EVENTS + '&GSuid=150&page=1')

    def test_detects_new_campaign_without_duplicates_or_nonofficial_links(self):
        html = PROMO_HTML + f'<a href="{NEW}main.gs">New</a>'
        s = snapshot(self.fixture(html))
        self.assertEqual([r['title'] for r in s['highlights']], ["New test event", "Merchant's Beginning"])
        self.assertFalse(promo_paths(BASE + '<span>Nothing promoted</span>'))

    def test_announcements(self):
        s = snapshot(self.fixture())
        self.assertEqual([r['title'] for r in s['announcements']], ['Exp Boost Event', 'Event Winner Notice'])
        self.assertEqual([r['followup'] for r in s['announcements']], [False, True])
        self.assertEqual(s['announcements'][0]['published'], '2026-11-19')

    def test_invalid_sources_fail_closed(self):
        with self.assertRaises(ValueError):
            board("<title>Access denied</title>", True)
        with self.assertRaises(ValueError):
            promo_paths("<title>Unrecognized homepage</title>")
        with self.assertRaises(ValueError):
            board(row(1, "Unrecognized date", "2026/12"), True)

    def test_identical_source_does_not_change_public_file(self):
        s = snapshot(self.fixture())
        t = datetime(2026, 12, 21, tzinfo=timezone.utc)
        with TemporaryDirectory() as td:
            path = Path(td) / 'global-events.json'
            self.assertTrue(publish(path, s, t))
            original = path.read_bytes()
            self.assertFalse(publish(path, s, datetime(2027, 1, 1, tzinfo=timezone.utc)))
            self.assertEqual(original, path.read_bytes())


if __name__ == "__main__":
    unittest.main()
