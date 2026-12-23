import json, tempfile, unittest, os, shutil
from pathlib import Path
from unittest.mock import patch
import render_site as site
class AliasTests(unittest.TestCase):
 def test_title_selection(self):
  for aliases in [['别名','第二个'],'别名',[' ','别名']]:
   self.assertEqual(site.display_title({'aliases':aliases},'原标题'),'别名')
  for aliases in [None,[],[''],42]:
   self.assertEqual(site.display_title({'aliases':aliases},'原标题'),'原标题')
 def test_full_render_alias_and_no_excerpt(self):
  original=Path.cwd()
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);shutil.copytree(original/'theme',root/'theme');os.chdir(root)
   try:
    (root/'content/notes').mkdir(parents=True)
    (root/'content/notes/demo.md').write_text('---\npublish: true\naliases: ["中文别名"]\n---\n正文保留',encoding='utf8')
    out=root/'out';(out/'static').mkdir(parents=True);(out/'notes').mkdir();(out/'tags').mkdir()
    source='<html><head><title>原标题</title></head><body><main id="main-content"></main><article><p>正文保留</p></article></body></html>'
    for name in ['index.html','projects.html','notes/demo.html','tags/index.html']:(out/name).write_text(source,encoding='utf8')
    (out/'static/contentIndex.json').write_text(json.dumps({'notes/demo':{'title':'原标题','filePath':'notes/demo.md','content':'不应出现在卡片的摘要','date':'2026-12-20','tags':['标签']}}),encoding='utf8')
    with patch.object(site.render_home,'main'):site.build(out)
    listing=(out/'notes/wiki/index.html').read_text(encoding='utf8');article=(out/'notes/demo.html').read_text(encoding='utf8')
    self.assertIn('<h2>中文别名</h2>',listing);self.assertNotIn('不应出现在卡片的摘要',listing)
    self.assertIn('<h1>中文别名</h1>',article);self.assertIn('<p>正文保留</p>',article);self.assertIn('<title>中文别名</title>',article)
    self.assertEqual(json.loads((out/'static/contentIndex.json').read_text(encoding='utf8'))['notes/demo']['title'],'中文别名')
   finally:os.chdir(original)
if __name__=='__main__':unittest.main()
