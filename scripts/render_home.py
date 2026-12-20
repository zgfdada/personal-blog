"""Compose the approved landing page from Quartz output and its real public index.
Native Graph/Search/Darkmode markup and resources are preserved, not reimplemented.
"""
import argparse,json,re,html,shutil
from pathlib import Path
from urllib.parse import quote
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
def main(output,theme):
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
 category_specs=[('智能家居','Home Assistant 与家庭自动化实践',['homeassistant','home-assistant','hass','智能家居','hermes'],'home'),('NAS 与自托管','把常用服务安放在自己的设备上',['nas','docker','自托管','flatnas'],'server'),('网络与组网','EasyTier、远程访问与网络排障',['easytier','网络','组网','vps','子网'],'network'),('项目与 AI','Sandy Home、3D Home 与 Hermes',['sandy','3dhome','3d-home','hermes','ai'],'code')]
 icons={'home':'<path d="m3 11 9-8 9 8v10H3z"/><path d="M9 21v-8h6v8"/>','server':'<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 4 16 4 16 0V5M4 12c0 4 16 4 16 0"/>','network':'<circle cx="12" cy="5" r="3"/><circle cx="5" cy="19" r="3"/><circle cx="19" cy="19" r="3"/><path d="m10 8-4 8m8-8 4 8M8 19h8"/>','code':'<path d="m7 6-5 6 5 6m10-12 5 6-5 6m-3-15-4 18"/>'}
 cards=[]
 for title,desc,words,icon in category_specs:
  matching=[(slug,d) for slug,d in articles if any(w in (d.get('title','')+' '+' '.join(d.get('tags',[]))).lower() for w in words)]
  target='notes/wiki/'
  if matching:
   tags=matching[0][1].get('tags',[]);tag=next((t for t in tags if any(w in t.lower() for w in words)),None)
   if tag:target='tags/'+tag
  caption='查看文章 →' if matching else '持续整理中'
  cards.append('<a class="topic-card internal" href="'+url(target)+'"><svg viewBox="0 0 24 24" aria-hidden="true">'+icons[icon]+'</svg><h2>'+title+'</h2><p>'+desc+'</p><span>'+caption+'</span></a>')
 rows=[]
 for slug,d in articles[:6]:
  tags=''.join(link('tags/'+t,t,'topic-pill') for t in d.get('tags',[])[:4]);title=re.sub(r' - 我的博客$','',d.get('title',slug))
  rows.append('<li><span class="note-icon" aria-hidden="true">▤</span><div>'+link(slug,title,'note-title')+'<div class="note-tags">'+tags+'</div></div></li>')
 recent=''.join(rows) or '<li class="empty-notes">笔记正在整理，欢迎稍后再来。</li>'
 nav=''.join(link(slug,label,'active' if not slug else '') for slug,label in [('', '首页'),('notes/wiki/','文章'),('tags/','标签'),('projects','项目'),('about','关于')])
 # Native components retain their identity and corresponding bundled scripts.
 body='<div id="quartz-root"><div class="home-shell"><header class="home-header"><a class="home-brand internal" href="'+url()+'"><span class="brand-mark" aria-hidden="true"></span>图哥的小匣子</a><div class="home-search">'+search+'</div><nav class="home-nav" aria-label="主导航">'+nav+'</nav>'+dark+'<details class="mobile-nav"><summary aria-label="展开导航">☰</summary><nav aria-label="手机导航">'+nav+'</nav></details></header><main id="main-content"><section class="home-hero" aria-labelledby="home-title"><div class="hero-copy"><p class="eyebrow">记录 · 实践 · 分享</p><h1 id="home-title"><span>把折腾的经验，</span><br/>整理成能用的知识。</h1><p class="hero-description">分享智能家居、NAS 自托管与网络实践，<br class="desktop-break"/>让每一次探索都有迹可循。</p><div class="hero-actions">'+link('notes/wiki/','开始阅读 →','primary-button')+link('tags/','浏览标签','secondary-button')+'</div><div class="hero-topics"><span>智能家居</span><span>NAS</span><span>Docker</span><span>网络组网</span><span>AI 实践</span></div></div><section class="home-graph" aria-label="公开内容关系图谱">'+graph+'<p class="graph-caption">文章与标签，连接每一次探索<span>拖动探索 · 点击阅读</span></p></section></section><section class="topic-grid" aria-label="探索主题">'+''.join(cards)+'</section><section class="recent-section" id="recent"><div class="section-heading"><h2>最近更新</h2>'+link('notes/wiki/','全部文章 →')+'</div><ul class="recent-list">'+recent+'</ul></section></main><footer class="home-footer"><span>图哥的小匣子 · 记录与分享</span><span>Built with Quartz · <a href="https://github.com/zgfdada/personal-blog">GitHub ↗</a></span></footer></div></div>'
 source=re.sub(r'(<body\b[^>]*>).*?(</body>)',lambda m:m.group(1)+body+m.group(2),source,flags=re.S)
 source=source.replace('</head>','<link rel="stylesheet" href="'+base+'/static/homepage.css" data-persist="true"/></head>')
 page.write_text(source,encoding='utf-8');shutil.copyfile(theme/'homepage.css',out/'static/homepage.css')
 print('Rendered homepage:',len(articles),'public articles; native graph/search/darkmode preserved')
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('output');parser.add_argument('--theme',default='theme');args=parser.parse_args();main(args.output,args.theme)
