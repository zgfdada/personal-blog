import json, tempfile, unittest, importlib.util
from pathlib import Path
spec=importlib.util.spec_from_file_location('home',Path(__file__).with_name('render_home.py'));home=importlib.util.module_from_spec(spec);spec.loader.exec_module(home)
class HomeTests(unittest.TestCase):
 def test_native_components_and_public_index(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);(root/'static').mkdir();theme=root/'theme';theme.mkdir();(theme/'homepage.css').write_text('/* test */')
   source='<html><head></head><body data-slug="index" data-basepath="/personal-blog"><div class="graph"><div data-cfg="{&quot;depth&quot;:1}"></div></div><div class="search"><input/><button>Search</button></div><button class="darkmode">Dark</button></body><script src="native.js"></script></html>'
   (root/'index.html').write_text(source,encoding='utf-8');(root/'static/contentIndex.json').write_text(json.dumps({'notes/wiki/a':{'title':'<unsafe>','tags':['docker-compose'],'date':'2026-01-01'},'notes/wiki/index':{'title':'Folder'},'about':{'title':'About'}}))
   home.main(root,theme);result=(root/'index.html').read_text(encoding='utf-8')
   self.assertIn('<script src="native.js"></script>',result)
   self.assertIn('&lt;unsafe&gt;',result)
   self.assertNotIn('note-title">Folder',result)
   self.assertNotIn('note-title">About',result)
   self.assertEqual(result.count('class="graph"'),1)
   self.assertIn('&quot;depth&quot;: -1',result)
 def test_missing_native_component_fails(self):
  with self.assertRaises(ValueError): home.Component('<div>none</div>','graph').result()
if __name__=='__main__':unittest.main()
