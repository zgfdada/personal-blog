"""Compose the approved landing page from Quartz output and its real public index.
Native Graph/Search/Darkmode markup and resources are preserved, not reimplemented.
"""
import argparse,json,re,html,shutil,yaml
from pathlib import Path
from urllib.parse import quote,urlsplit
from html.parser import HTMLParser
VOID={'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
class Component(HTMLParser):
 def __init__(self,source,classname):
  super().__init__(convert_charrefs=False);self.source=source;self.classname=classname;self.start=None;self.end=None;self.depth=0;self.offsets=[0]
  for line in source.splitlines(keepends=True):self.offsets.append(self.offsets[-1]+len(line))
  self.feed(source)
 def pos(self):line,column=self.getpos();return self.offsets[line-1]+column
 def handle_starttag(self,tag,attrs):
  if self.end is not None:return
  if self.start is None:
   if self.classname not in (dict(attrs).get('class') or '').split():return
   self.start=self.pos()
  if tag not in VOID:self.depth+=1
 def handle_endtag(self,tag):
  if self.start is None or self.end is not None:return
  self.depth-=1
  if self.depth==0:self.end=self.source.find('>',self.pos())+1
 def handle_startendtag(self,tag,attrs):
  self.handle_starttag(tag,attrs)
  if tag not in VOID:self.handle_endtag(tag)
 def result(self):
  if self.start is None or self.end is None:raise ValueError('Missing Quartz component: '+self.classname)
  return self.source[self.start:self.end]
def card_image(candidate,out,url,theme=None):
 """Only fetch public Lsky image paths. Keep the original URL on failure."""
 if not re.fullmatch(r'https://img\.700117\.xyz/\d{4}/\d{2}/\d{2}/[\w-]+\.(?:png|jpe?g|webp)',candidate,re.I|re.ASCII):
  return candidate
 import hashlib,io,urllib.request
 from PIL import Image,ImageOps
 class NoRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*args):return None
 try:
  cached=theme/'covers'/(hashlib.sha256(candidate.encode()).hexdigest()+'.webp') if theme else None
  if cached and cached.is_file():
   result=cached.read_bytes()
  else:
   import os
   if os.environ.get("QUARTZ_WITHDRAW")=="true":return candidate
   request=urllib.request.Request(candidate,headers={'User-Agent':'PersonalBlog-Cover/1.0','Accept':'image/*'})
   with urllib.request.build_opener(NoRedirect).open(request,timeout=15) as response:
    data=response.read(20*1024*1024+1)
   if len(data)>20*1024*1024:return candidate
   with Image.open(io.BytesIO(data),formats=['PNG','JPEG','WEBP']) as image:
    if image.width*image.height>24000000 or getattr(image,'is_animated',False):return candidate
    image.thumbnail((800,800),Image.Resampling.LANCZOS)
    buf=io.BytesIO()
    ImageOps.exif_transpose(image).save(buf,'WEBP',quality=80,method=5)
   result=buf.getvalue()
   if len(result)>=len(data):return candidate
  path='static/cover-'+hashlib.sha256(result).hexdigest()[:20]+'.webp'
  (out/path).write_bytes(result)
  return url(path)
 except (OSError,ValueError,Image.DecompressionBombError) as error:
  print('::warning::Cover thumbnail skipped:',type(error).__name__)
  return candidate

def inline_logo(theme):
 # Three physical pixels per CSS pixel at the largest display size.
 import base64,io
 from PIL import Image
 with Image.open(theme/'blog-logo.png') as source:
  logo=source.convert('RGBA')
  logo.thumbnail((132,132),Image.Resampling.LANCZOS)
  data=io.BytesIO()
  logo.save(data,'WEBP',quality=90,method=6)
 return 'data:image/webp;base64,'+base64.b64encode(data.getvalue()).decode('ascii')

def main(output,theme,content="content"):
 out=Path(output);theme=Path(theme);page=out/'index.html';source=page.read_text(encoding='utf-8');index=json.loads((out/'static/contentIndex.json').read_text(encoding='utf-8'))
 base=re.search(r'data-basepath="([^"]*)"',source).group(1).rstrip('/')
 def url(slug=''):return base+'/'+quote(slug,safe='/#-')
 def link(slug,label,cls=''):return '<a class="internal '+cls+'" href="'+url(slug)+'">'+html.escape(label)+'</a>'
 graph=Component(source,'graph').result();search=Component(source,'search').result();dark=Component(source,'darkmode').result()
 def cfg(match):
  value=json.loads(html.unescape(match.group(1)));value.update(depth=-1,scale=0.85,fontSize=0.9,linkDistance=75,repelForce=0.8,showTags=True)
  return 'data-cfg="'+html.escape(json.dumps(value),quote=True)+'"'
 graph=re.sub(r'data-cfg="([^"]+)"',cfg,graph)
 articles=[(slug,data) for slug,data in index.items() if slug.startswith('notes/') and not slug.endswith('/index')]
 articles.sort(key=lambda item:(item[1].get('date') or '',item[0]),reverse=True)
 cards=[]
 root=Path(content).resolve()
 for slug,d in articles[:4]:
  note=(root/d.get('filePath','')).resolve();cover=''
  if note.is_relative_to(root) and note.is_file():
   text=note.read_text(encoding='utf-8-sig');front=re.match(r'^---\r?\n(.*?)\r?\n---(?:\r?\n|$)',text,re.S)
   meta=yaml.safe_load(front.group(1)) if front else {}
   candidate=(meta or {}).get('cover','')
   if isinstance(candidate,str) and candidate:
    parsed=urlsplit(candidate)
    if parsed.scheme=='https' and parsed.hostname and not parsed.username and not parsed.password:
     cover='<img class="card-cover" src="'+html.escape(card_image(candidate,out,url,theme),quote=True)+'" alt="" loading="lazy"/>'
  title=re.sub(r' - 我的博客$','',d.get('title',slug))
  tags=''.join('<span>'+html.escape(t)+'</span>' for t in d.get('tags',[])[:3])
  cards.append('<a class="recent-card internal" data-no-popover="true" href="'+url(slug)+'"><div class="card-cover-frame">'+(cover or '<div class="cover-placeholder">图哥的小匣子</div>')+'</div><div class="card-details"><h3>'+html.escape(title)+'</h3><div class="card-tags">'+tags+'</div></div></a>')
 recent=''.join(cards) or '<p class="empty-notes">笔记正在整理，欢迎稍后再来。</p>'
 nav=''.join(link(slug,label,'active' if not slug else '') for slug,label in [('', '首页'),('notes/wiki/','文章'),('tags/','标签'),('projects','项目'),('about','关于')])
 # Native components retain their identity and corresponding bundled scripts.
 body='<div id="quartz-root"><div class="home-shell"><header class="home-header"><a class="home-brand internal" href="'+url()+'"><img class="brand-logo" width="44" height="44" src="'+inline_logo(theme)+'" alt=""/>图哥的小匣子</a><div class="home-search">'+search+'</div><nav class="home-nav" aria-label="主导航">'+nav+'</nav>'+dark+'<details class="mobile-nav"><summary aria-label="展开导航">☰</summary><nav aria-label="手机导航">'+nav+'</nav></details></header><main id="main-content"><section class="home-hero" aria-labelledby="home-title"><div class="hero-copy"><p class="eyebrow">记录 · 实践 · 分享</p><h1 id="home-title"><span>把折腾的经验，</span><br/>整理成能用的知识。</h1><p class="hero-description">分享智能家居、NAS 自托管与网络实践，<br class="desktop-break"/>让每一次探索都有迹可循。</p><div class="hero-actions">'+link('notes/wiki/','开始阅读 →','primary-button')+link('tags/','浏览标签','secondary-button')+'</div><div class="hero-topics"><span>智能家居</span><span>NAS</span><span>Docker</span><span>网络组网</span><span>AI 实践</span></div></div><section class="home-graph" aria-label="公开内容关系图谱">'+graph+'<p class="graph-caption">文章与标签，连接每一次探索<span>拖动探索 · 点击阅读</span></p></section></section><section class="recent-section" id="recent"><div class="section-heading"><h2>最近更新</h2>'+link('notes/wiki/','全部文章 →')+'</div><div class="recent-card-grid">'+recent+'</div></section></main><footer class="home-footer"><span>图哥的小匣子 · 记录与分享</span><span>Built with Quartz</span></footer></div></div>'
 source=re.sub(r'(<body\b[^>]*>).*?(</body>)',lambda m:m.group(1)+body+m.group(2),source,flags=re.S)
 source=source.replace('</head>','<link rel="stylesheet" href="'+base+'/static/homepage.css" data-persist="true"/></head>')
 page.write_text(source,encoding='utf-8');shutil.copyfile(theme/'homepage.css',out/'static/homepage.css');shutil.copyfile(theme/'blog-logo.png',out/'static/blog-logo.png')
 print('Rendered homepage:',len(articles),'public articles; native graph/search/darkmode preserved')
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('output');parser.add_argument('--theme',default='theme');parser.add_argument('--content',default='content');args=parser.parse_args();main(args.output,args.theme,args.content)
