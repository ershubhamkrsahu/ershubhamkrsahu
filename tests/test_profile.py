import importlib.util
from pathlib import Path
import sys
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from generate_analytics import streaks,PublicCalendar
from validate_profile import validate_svg
from merge_generated import merge
from render_dashboard import picture

class ProfileTests(unittest.TestCase):
    def test_streaks(self):
        def days(counts):return [{'contributionCount':n} for n in counts]
        self.assertEqual(streaks(days([])),(0,0))
        self.assertEqual(streaks(days([0,0,0])),(0,0))
        self.assertEqual(streaks(days([1,2,0])),(2,2))
        self.assertEqual(streaks(days([1,2,0,0])),(0,2))
        self.assertEqual(streaks(days([1,0,1,1,1])),(3,3))
    def test_public_calendar(self):
        p=PublicCalendar();p.feed('<td id="d" data-date="2026-12-12" data-level="4"></td><tool-tip for="d">1,234 contributions on December 12th.</tool-tip>')
        self.assertEqual(p.counts,{'2026-12-12':1234})
        self.assertEqual(p.levels['2026-12-12'],4)
    def test_reject_unsafe_svg(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)/'bad.svg'
            for body in ['<script>alert(1)</script>','<image href="https://evil.test/x"/>','<rect onload="alert(1)"/>','<style>@import "https://evil.test";</style>']:
                p.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10">'+body+'</svg>')
                with self.assertRaises(AssertionError): validate_svg(p)
    def test_preserve_pair_on_failure(self):
        with tempfile.TemporaryDirectory() as temp:
            source=Path(temp)/'in';dest=Path(temp)/'out'
            for root in [source,dest]:(root/'contributions').mkdir(parents=True)
            for theme in ['light','dark']:(dest/f'contributions/pacman-{theme}.svg').write_text('last valid')
            (source/'contributions/pacman-light.svg').write_text((ROOT/'assets/branding/hero-light.svg').read_text())
            self.assertEqual(merge(source,dest),0)
            (source/'contributions/pacman-dark.svg').write_text('not SVG')
            self.assertEqual(merge(source,dest),0)
            self.assertEqual((dest/'contributions/pacman-light.svg').read_text(),'last valid')
    def test_valid_pairs_publish_and_unknown_files_do_not(self):
        with tempfile.TemporaryDirectory() as temp:
            source=Path(temp)/'in';dest=Path(temp)/'out'
            (source/'contributions').mkdir(parents=True)
            for theme in ['light','dark']:
                (source/f'contributions/pacman-{theme}.svg').write_bytes((ROOT/f'assets/branding/hero-{theme}.svg').read_bytes())
            (source/'unrelated.txt').write_text('must not publish')
            self.assertEqual(merge(source,dest),2)
            self.assertFalse((dest/'unrelated.txt').exists())
            self.assertEqual(merge(source,dest),2)
            self.assertEqual((dest/'contributions/pacman-dark.svg').read_bytes(),(source/'contributions/pacman-dark.svg').read_bytes())
    def test_summary_failure_preserves_complete_cache(self):
        import runpy
        from types import SimpleNamespace
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            names=[f'{card}-{theme}.svg' for theme in ['light','dark'] for card in ['repos-per-language','productive-time']]
            for name in names: (root/name).write_text('previous')
            svg=(ROOT/'assets/branding/hero-light.svg').read_bytes()
            responses=[SimpleNamespace(returncode=n,stdout=svg) for n in [0,1,0,0]]
            with patch.object(sys,'argv',['cache_summary.py','--output',temp]), patch('subprocess.run',side_effect=responses):
                with self.assertRaises(SystemExit): runpy.run_path(str(ROOT/'scripts/cache_summary.py'),run_name='__main__')
            self.assertTrue(all((root/name).read_text()=='previous' for name in names))
    def test_snapshot_is_complete_and_aggregate_only(self):
        import json
        from datetime import date, timedelta
        data=json.loads((ROOT/'generated/analytics/public-data.json').read_text())
        days=[d for w in data['calendar']['weeks'] for d in w['contributionDays']]
        self.assertGreaterEqual(len(days),350)
        self.assertEqual(sum(d['contributionCount'] for d in days),data['calendar']['totalContributions'])
        dates=[date.fromisoformat(d['date']) for d in days]
        self.assertTrue(all(b-a==timedelta(days=1) for a,b in zip(dates,dates[1:])))
        self.assertIsInstance(data['repositories'],int)
        self.assertNotIn('nodes',data)
    def test_first_run_has_no_missing_images(self):
        with tempfile.TemporaryDirectory() as temp:
            result=picture(Path(temp),'metrics/habits','Metrics')
            self.assertNotIn('<img',result)
            self.assertIn('awaiting',result)
    def test_preserved_introduction_and_heroes(self):
        import subprocess
        old=subprocess.check_output(['git','show','1930bb0:README.md'],cwd=ROOT,text=True)
        current=(ROOT/'README.md').read_text()
        about=lambda s:s.split('## About me')[1].split('## Engineering domains')[0]
        self.assertEqual(about(old),about(current))
        for theme in ['light','dark']:
            name=f'assets/branding/hero-{theme}.svg'
            self.assertEqual((ROOT/name).read_bytes(),subprocess.check_output(['git','show','1930bb0:'+name],cwd=ROOT))
if __name__=='__main__':unittest.main()
