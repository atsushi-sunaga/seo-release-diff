import io, json, sys, tempfile, unittest
from pathlib import Path
from email.message import Message
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from capture import capture, validate_url, MAX
class Response:
 def __init__(self,code=200,body=b'<html><title>test</title></html>',ct='text/html; charset=utf-8',robots=(),location=None,encoding=None):
  self.code=code;self.body=body;self.headers=Message();self.headers['Content-Type']=ct
  for v in robots:self.headers['X-Robots-Tag']=v
  if location:self.headers['Location']=location
  if encoding:self.headers['Content-Encoding']=encoding
 def read(self,n):return self.body[:n]
 def __enter__(self):return self
 def __exit__(self,*args):pass
class CaptureTests(unittest.TestCase):
 def check(self,r):
  with patch('capture.urllib.request.build_opener') as o:
   o.return_value.open.return_value=r
   result=capture('https://example.com/guide/')
   self.assertEqual(o.return_value.open.call_count,1)
   return result
 def test_url_valid(self):self.assertEqual(validate_url('https://example.com/a?q=1'),'https://example.com/a?q=1')
 def test_url_invalid(self):
  for u in ['file:///etc/passwd','javascript:alert(1)','https://user:pass@example.com','https://example.com:8080','https://example.com/#x','https://example.com/a b','http://']:
   with self.subTest(u=u),self.assertRaises(ValueError):validate_url(u)
 def test_success(self):self.assertEqual(self.check(Response())['status'],200)
 def test_robots_multiple(self):self.assertEqual(self.check(Response(robots=('noindex','googlebot: nofollow')))['robots_headers'],['noindex','googlebot: nofollow'])
 def test_redirect(self):self.assertEqual(self.check(Response(301,location='/new'))['location'],'/new');self.assertIsNone(self.check(Response(301))['html'])
 def test_404(self):self.assertIsNone(self.check(Response(404))['html'])
 def test_nonhtml(self):self.assertIsNone(self.check(Response(ct='application/pdf'))['html'])
 def test_encoding(self):self.assertEqual(self.check(Response(body='日本語'.encode('shift_jis'),ct='text/html; charset=shift_jis'))['html'],'日本語')
 def test_bad_encoding(self):
  with self.assertRaises(UnicodeDecodeError):self.check(Response(body=b'\xff'))
 def test_limit(self):
  with self.assertRaises(ValueError):self.check(Response(body=b'x'*(MAX+1)))
 def test_compression(self):
  with self.assertRaises(ValueError):self.check(Response(encoding='gzip'))
if __name__=='__main__':unittest.main()
