import base64,io,re
from PIL import Image
import json, tempfile, unittest, importlib.util
from pathlib import Path
spec=importlib.util.spec_from_file_location('home',Path(__file__).with_name('render_home.py'));home=importlib.util.module_from_spec(spec);spec.loader.exec_module(home)
class HomeTests(unittest.TestCase):
 def test_native_components_and_public_index(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);(root/'static').mkdir();theme=root/'theme';theme.mkdir();Image.new('RGBA',(400,400),(0,128,255,128)).save(theme/'blog-logo.png');(theme/'homepage.css').write_text('/* test */')
   source='<html><head></head><body data-slug="index" data-basepath="/personal-blog"><div class="graph"><div data-cfg="{&quot;depth&quot;:1}"></div></div><div class="search"><input/><button>Search</button></div><button class="darkmode">Dark</button></body><script src="native.js"></script></html>'
   (root/'index.html').write_text(source,encoding='utf-8');(root/'static/contentIndex.json').write_text(json.dumps({'notes/wiki/a':{'title':'<unsafe>','tags':['docker-compose'],'date':'2026-01-01'},'notes/wiki/index':{'title':'Folder'},'about':{'title':'About'}}))
   home.main(root,theme);result=(root/'index.html').read_text(encoding='utf-8')
   logo=re.search(r'class="brand-logo"[^>]+src="data:image/webp;base64,([^"]+)"',result)
   self.assertNotIn('static/blog-logo.png',result)
   self.assertIn('<span>Built with Quartz</span></footer>',result)
   self.assertNotIn('github.com/zgfdada/personal-blog',result)
   with Image.open(io.BytesIO(base64.b64decode(logo[1]))) as image:
    self.assertEqual((image.format,image.size,image.mode),('WEBP',(132,132),'RGBA'))
   self.assertIn('<script src="native.js"></script>',result)
   self.assertIn('&lt;unsafe&gt;',result)
   self.assertNotIn('note-title">Folder',result)
   self.assertNotIn('note-title">About',result)
   self.assertEqual(result.count('class="graph"'),1)
   self.assertIn('&quot;depth&quot;: -1',result)
 def test_card_image(self):
  import io
  from unittest.mock import patch
  from PIL import Image
  original='https://img.700117.xyz/2026/12/20/abc.png'
  with tempfile.TemporaryDirectory() as tmp, patch('urllib.request.build_opener') as opener:
   root=Path(tmp);(root/'static').mkdir()
   self.assertEqual(home.card_image('https://example.org/a.png',root,str),'https://example.org/a.png')
   opener.assert_not_called()
   data=io.BytesIO()
   Image.new('RGB',(1400,700),'green').save(data,'PNG');data.seek(0)
   opener.return_value.open.return_value=data
   path=home.card_image(original,root,str)
   with Image.open(root/path) as image:
    self.assertEqual((image.format,image.size),('WEBP',(800,400)))
   import hashlib
   (root/'covers').mkdir()
   (root/'covers'/(hashlib.sha256(original.encode()).hexdigest()+'.webp')).write_bytes((root/path).read_bytes())
   opener.reset_mock()
   self.assertEqual(home.card_image(original,root,str,root),path)
   opener.assert_not_called()
   with patch.dict('os.environ',{'QUARTZ_WITHDRAW':'true'}):
    self.assertEqual(home.card_image(original,root,str),original)
    opener.assert_not_called()
   opener.return_value.open.side_effect=TimeoutError()
   self.assertEqual(home.card_image(original,root,str),original)
 def test_missing_native_component_fails(self):
  with self.assertRaises(ValueError): home.Component('<div>none</div>','graph').result()
if __name__=='__main__':unittest.main()
