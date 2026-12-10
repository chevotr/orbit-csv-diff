from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from compare import compare, main


class CompareTests(unittest.TestCase):
    def setUp(self):
        workspace = TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.before = Path(workspace.name) / 'before.csv'
        self.after = Path(workspace.name) / 'after.csv'

    def write_tables(self, before, after):
        self.before.write_text(before, encoding='utf-8')
        self.after.write_text(after, encoding='utf-8')

    def run_cli(self, *flags):
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            status = main([str(self.before), str(self.after), '--key', 'id', *flags])
        return status, stdout.getvalue(), stderr.getvalue()

    def test_added_removed_and_changed(self):
        self.write_tables('id,price\n1,10\n2,20\n', 'id,price\n3,30\n1,15\n')
        report = compare(self.before, self.after, 'id', ',')
        self.assertEqual(report['rows_added'], [{'id': '3', 'price': '30'}])
        self.assertEqual(report['rows_removed'], [{'id': '2', 'price': '20'}])
        self.assertEqual(report['rows_changed'], [{'key': '1', 'cells': {'price': {'before': '10', 'after': '15'}}}])

    def test_order_bom_quoting_and_multiline(self):
        self.write_tables('\ufeffid;name\n1;"hi; there"\n2;"line\ntwo"\n', 'name;id\n"line\ntwo";2\n"hi; there";1\n')
        status, output, errors = self.run_cli('--delimiter', ';', '--json', '--check')
        self.assertEqual((status, errors), (0, ''))
        self.assertEqual(json.loads(output)['rows_changed'], [])

    def test_column_changes_are_reported_separately(self):
        self.write_tables('id,old\na,x\n', 'id,new\na,y\n')
        status, output, _ = self.run_cli('--json', '--check')
        report = json.loads(output)
        self.assertEqual(status, 1)
        self.assertEqual(report['columns_added'], ['new'])
        self.assertEqual(report['columns_removed'], ['old'])
        self.assertEqual(report['rows_changed'], [])

    def test_duplicate_empty_and_missing_keys_or_bad_rows(self):
        for invalid, message in [
            ('id,name\n1,a\n1,b\n', 'duplicate key'),
            ('id,name\n,b\n', 'empty key'),
            ('sku,name\n1,b\n', 'missing key column'),
            ('id,name\n1,b,c\n', 'expected 2 fields'),
            ('id,id\n1,b\n', 'distinct, non-empty'),
            ('id,name\n1,"unclosed\n', 'unexpected end of data'),
        ]:
            with self.subTest(message=message):
                self.write_tables('id,name\n1,a\n', invalid)
                status, output, errors = self.run_cli()
                self.assertEqual((status, output), (2, ''))
                self.assertIn(message, errors)

    def test_text_and_default_exit_code(self):
        self.write_tables('id,name\n1,a\n', 'id,name\n1,b\n')
        status, output, errors = self.run_cli()
        self.assertEqual((status, errors), (0, ''))
        self.assertIn("'a' → 'b'", output)


if __name__ == '__main__':
    unittest.main()
