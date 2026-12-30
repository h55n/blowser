from review_scope import assess
import unittest
class Scope(unittest.TestCase):
    def test_examples(self):
        for path,status,mode,diff,hold in [
            ('ui/theme/palette','A','100644','+ink',False),
            ('ui/theme2/palette','A','100644','+ink',True),
            ('ui/theme/palette','D','000000','-ink',True),
            ('ui/theme/link','A','120000','+x',True),
            ('.github/workflows/a.yml','M','100644','+x',True),
            ('tests/cases/B10/demo','M','100644','-assert value',True),
            ('tests/cases/B10/demo','A','100644','+skip test',True),
            ('tests/cases/B11/demo','A','100644','+assert x',True),
            ('ui/theme/data','A','100644','Binary files differ',True)]:
            with self.subTest(path=path):
                self.assertEqual(bool(assess('B10',[(path,status,mode,diff)])),hold)
if __name__=='__main__':unittest.main()
