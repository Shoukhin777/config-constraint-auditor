# Created and owned by Shoukhin.
import unittest,json
from tool import audit,pairs
def rule(op,p="/a",i="r",**kw):return dict(id=i,pointer=p,op=op,**kw)
def run(d,*rules):return audit(dict(document=d,rules=list(rules)))
class Tests(unittest.TestCase):
    def test_present_null(self):self.assertTrue(run({"a":None},rule("present"))["passed"])
    def test_absent(self):self.assertTrue(run({},rule("absent"))["passed"])
    def test_equals(self):self.assertTrue(run({"a":1},rule("equals",value=1))["passed"])
    def test_exact_type(self):self.assertFalse(run({"a":True},rule("equals",value=1))["passed"])
    def test_range(self):
        self.assertTrue(run({"a":8},rule("integer_range",minimum=1,maximum=8))["passed"])
        self.assertFalse(run({"a":True},rule("integer_range",minimum=0,maximum=8))["passed"])
    def test_pointer(self):self.assertTrue(run({"a/b":[{"~x":1}]},rule("equals","/a~1b/0/~0x",value=1))["passed"])
    def test_no_values(self):
        r=run({"a":"private-example"},rule("equals",value="different"));self.assertNotIn("private-example",json.dumps(r));self.assertNotIn("/a",json.dumps(r))
    def test_missing(self):self.assertEqual(run({},rule("equals",value=1))["rules"][0]["reason"],"missing")
    def test_invalid(self):
        for rr in (rule("unknown"),rule("equals"),rule("equals",value=[]),rule("present","/~3"),rule("present","/a/0"),rule("integer_range",minimum=3,maximum=1)):
            with self.assertRaises(ValueError):run({"a":2},rr)
        with self.assertRaises(ValueError):run({},rule("present"),rule("absent"))
        with self.assertRaises(ValueError):json.loads('{"x":1,"x":2}',object_pairs_hook=pairs)
