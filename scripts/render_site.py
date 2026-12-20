"""Apply the approved layouts to the public Quartz output only."""
import hashlib, html, json, re, shutil, sys
from pathlib import Path
from urllib.parse import quote
import yaml
import render_home

BASE = '/personal-blog/'
THEME = Path('theme/site')
esc = html.escape

def read(f):
    return f.read_text(encoding='utf8')

def template(name):
    return read(THEME / (name + '.html'))

def url(key):
    return BASE + quote(key)

def header(active):
    bar = template('header').replace('internal active" aria-current="page"', 'internal "')
    old = 'class="internal " href="' + url(active) + '"'
    return bar.replace(old, 'class="internal active" aria-current="page" href="' + url(active) + '"')

def layout(page, active, body, css='', js=''):
    source = read(page)
    resources = ''.join(f'<link rel="stylesheet" href="{BASE}static/{n}.css">' for n in ('fixed-header '+css+' site-wide').split())
    resources += ''.join(f'<script defer src="{BASE}static/{n}.js"></script>' for n in ('fixed-header '+js).split())
    source = source.replace('</head>', resources+'</head>')
    source = re.sub(r'(<body\b[^>]*>).*?</body>', lambda m:m[1]+header(active)+body+'</body>',source,flags=re.S)
    page.write_text(source,encoding='utf8')

def frame(main):
    return '<div id="quartz-root" class="page" data-frame="default"><div id="quartz-body">'+main+'<div class="ab-foot">© 2026 图哥的小匣子</div></div></div>'

def reader(source, d, pos, keys, index):
    article = re.search(r'<article\b[^>]*>(.*?)</article>',source,re.S)[1]
    article = re.sub(r'^\s*<h1\b[^>]*>.*?</h1>', '', article, count=1,flags=re.S)
    toc = ''
    for level, anchor, title in re.findall(r'<h([23]) id="([^"]+)"[^>]*data-heading="([^"]*)"',article):
        sub = 'sub' if level=='3' else ''
        toc += f'<a data-router-ignore class="{sub}" href="#{anchor}">{title}</a>'
    def neighbor(i,label,empty):
        if not 0 <= i < len(keys):
            return f'<span aria-disabled="true"><small>{label}</small>{empty}</span>'
        key = keys[i]
        return f'<a data-router-ignore href="{url(key)}"><small>{label}</small>{esc(index[key]["title"])}</a>'
    minutes = max(1, (len(d.get('content',''))+449)//450)
    previous = neighbor(pos-1,'← 上一篇','已是第一篇')
    following = neighbor(pos+1,'下一篇 →','已是最后一篇')
    return f'''<main id="article-browse" class="reader"><div id="progress"></div>
    <aside class="toc-reader" aria-label="文章目录"><strong>文章目录</strong>{toc}<button>↑ 返回顶部</button></aside>
    <div class="sheet"><div class="intro"><div><a data-router-ignore href="{BASE}notes/wiki/">← 全部文章</a>
    <h1>{esc(d['title'])}</h1><small>图哥　·　{esc((d.get('date') or '')[:10])}　·　约 {minutes} 分钟阅读</small></div>{d['art']}</div>
    <div class="copy">{article}</div>{template('tip')}
    <nav aria-label="文章翻页">{previous}{following}</nav><a data-router-ignore class="tip-index" href="{BASE}notes/wiki/">返回全部文章</a></footer>
    </div>{template('rail')}<dialog id="viewer" aria-label="放大图片"></dialog></main>'''

def build(out):
    static = out/'static'
    for f in THEME.iterdir():
        if f.suffix != '.html':
            shutil.copy2(f,static/f.name)
    shutil.copytree('theme/service-media',out/'service-media',dirs_exist_ok=True)
    shutil.copy2(THEME/'vps.html',out/'vps.html')
    index_path = static/'contentIndex.json'
    idx = json.loads(read(index_path))
    idx.pop('about',None)
    projects, keys = [], []
    root = Path('content/notes').resolve()
    for key,d in idx.items():
        if not key.startswith('notes/') or key.endswith('/index'):
            continue
        note = (Path('content')/d['filePath']).resolve()
        if not note.is_relative_to(root):
            raise ValueError('Unexpected public path')
        _,front,body = read(note).split('---',2)
        meta = yaml.safe_load(front)
        if meta.get('publish') is not True or meta.get('draft'):
            raise ValueError('Expected public notes only')
        if str(meta.get('type','')).lower() in ('project','项目'):
            pid = hashlib.sha256(d['filePath'][6:].encode()).hexdigest()[:16]
            markdown = re.sub(r'\]\((?:\.\./)+assets/','](https://zgfdada.github.io/personal-blog/notes/assets/',body)
            projects.append(dict(id=pid,title=d['title'].removesuffix(' - 我的博客').replace('easytier部署教程','EasyTier 部署教程'),content=markdown.strip()))
            d['isProject'] = True
            target = BASE+'projects#project='+pid
            (out/(key+'.html')).write_text(f'<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url={target}"><a href="{target}">查看项目</a>',encoding='utf8')
            continue
        keys.append(key)
        cover = meta.get('cover','')
        d['art'] = ''
        if isinstance(cover,str) and cover.startswith('https://'):
            src = render_home.card_image(cover,out,url,Path('theme'))
            d['art'] = f'<img class="ab-art" src="{esc(src)}" alt="">'
        d['summary'] = str(meta.get('description') or d.get('content',''))[:75]
    keys.sort(key=lambda k:(idx[k].get('date') or '', k),reverse=True)
    (static/'project-index.json').write_text(json.dumps(projects,ensure_ascii=False),encoding='utf8')
    index_path.write_text(json.dumps({k:v for k,v in idx.items() if not v.get('isProject')}),encoding='utf8')
    render_home.main(out,'theme')
    home = out/'index.html'
    main = re.search(r'<main .*?</main>',read(home),re.S)[0]
    main = main.replace('<a class="internal ', '<a data-router-ignore class="internal ').replace('</main>',template('services')+'</main>')
    layout(home,'','<div id="quartz-root"><div class="home-shell">'+main+'<footer class="home-footer"><span>图哥的小匣子 · 记录与分享</span><span>© 2026</span></footer></div></div>','services')
    cards = []
    for pos,key in enumerate(keys):
        d = idx[key]
        page = out/(key+'.html')
        layout(page,'notes/wiki/',frame(reader(read(page),d,pos,keys,idx)),'article-cards reader','reader')
        tags = ''.join('<span>'+esc(tag)+'</span>' for tag in d.get('tags',[])[:3])
        date = esc((d.get('date') or '')[:10])
        cards.append(f'''<a class="ab-card" data-router-ignore href="{url(key)}">{d.pop('art')}<div class="ab-copy"><h2>{esc(d['title'])}</h2><p>{esc(d.pop('summary'))}</p><div class="ab-tags">{tags}</div><div class="ab-meta"><img src="{BASE}static/blog-logo.png" alt="">图哥<time datetime="{date}">{date.replace('-','.')}</time></div></div></a>''')
    listing = template('list').replace('1 篇',str(len(keys))+' 篇')+'<div class="ab-cards">'+(''.join(cards) or '<p>暂无公开文章</p>')+'</div><nav class="ab-pager" aria-label="文章分页"></nav></section>'+template('rail')+'</main>'
    for folder in ('notes','notes/wiki'):
        page = out/folder/'index.html'
        if not page.exists():
            page.parent.mkdir(parents=True,exist_ok=True)
            page.write_text(read(home).replace('data-slug="index"',f'data-slug="{folder}/index"').replace('="./','="'+BASE),encoding='utf8')
        layout(page,'notes/wiki/',frame(listing),'article-cards','ab-pager')
    layout(out/'projects.html','projects',frame(template('projects')+template('rail')+'</main>'),'article-cards project-desk','marked.umd project-desk ab-pager')
    layout(out/'tags/index.html','tags/',template('tags'),'tags')
    index_path.write_text(json.dumps(idx,ensure_ascii=False),encoding='utf8')
    for page in out.rglob('*.html'):
        a = read(page)
        if 'id="sitebar"' not in a and '<body' in a:
            a = re.sub(r'<footer\b.*?</footer>', '<footer>© 2026 图哥的小匣子</footer>',a,flags=re.S)
            a = re.sub(r'(<body\b[^>]*>)', lambda m:m[1]+header('tags/'),a,count=1)
            a = a.replace('</head>',f'<link rel="stylesheet" href="{BASE}static/fixed-header.css"><script defer src="{BASE}static/fixed-header.js"></script></head>')
            page.write_text(a,encoding='utf8')
    print('Articles:',len(keys),'Projects:',len(projects))

if __name__ == '__main__':
    build(Path(sys.argv[1]))
