import json
from pathlib import Path
import unittest
from collector.watch_capacity import review
from test_watched_vacancies import row, RecordedClient, page, NOW, SOURCE
from collector.watched_vacancies import collect_records

URL='https://jobs.acme.example/stage-hr/'


class Capacity(unittest.TestCase):
    def cycle(self, date, prior=None, jobs=(), **changes):
        r=dict(checked_at='2027-01-'+date+':00:00+00:00', ended_vacancies=[URL])
        r.update(changes)
        return review([row()],r,prior or {},jobs),r

    def test_three_days_and_elapsed(self):
        _,a=self.cycle('01T12')
        _,b=self.cycle('01T13',a)
        self.assertEqual(b['end_streaks'][URL]['days'],1)
        _,c=self.cycle('02T13',b)
        self.assertTrue(self.cycle('03T11',c)[0])
        self.assertFalse(self.cycle('03T12',c)[0])
        self.assertTrue(self.cycle('03T12',c,[dict(url=URL,status='open')])[0])

    def test_reset(self):
        _,a=self.cycle('01T12')
        _,b=self.cycle('02T12',a)
        for changes in [dict(ended_vacancies=[]),dict(unread_vacancies=[dict(url=URL,error='429')])]:
            rows,c=self.cycle('03T12',b,**changes)
            self.assertTrue(rows)
            self.assertTrue(self.cycle('04T12',c)[0])

    def test_500(self):
        sources=json.loads((Path(__file__).resolve().parents[1]/'data/sources.json').read_text())
        config=next(x for x in sources if x['id']==SOURCE['id'])
        self.assertEqual(config['max_requests'],1010)
        rows=[row(URL+str(i)) for i in range(500)]
        client=RecordedClient(*([page()]*500))
        result=collect_records(SOURCE,client,rows,NOW)
        self.assertEqual(len(result),500)
        self.assertEqual(client.urls,[r['url'] for r in rows])

    def test_resume_only_existing_rows(self):
        rows=[row(URL+str(i)) for i in range(3)]
        client=RecordedClient(page(),page(),page())
        collect_records(dict(SOURCE,resume_watch=URL+'2'),client,rows,NOW)
        self.assertEqual(client.urls,[URL+'2',URL+'0',URL+'1'])

    def test_persistent(self):
        from tempfile import TemporaryDirectory
        from collector.watch_capacity import update
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            path=root/'watched-vacancies.json'
            path.write_text(json.dumps([row()]))
            catalog='{"jobs":[]}'
            (root/'catalog.json').write_text(catalog)
            previous=dict(sources=[])
            for day in ('01','02','03'):
                report=dict(id=SOURCE['id'],checked_at=f'2027-01-{day}T12:00:00+00:00',
                            status='partial',feed_records=1,ended_vacancies=[URL])
                current=dict(sources=[report])
                update(root,current,previous)
                previous=current
            self.assertEqual(json.loads(path.read_text()),[])
            self.assertEqual((root/'catalog.json').read_text(),catalog)
