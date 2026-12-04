"""Generate readable case guides and a sitemap from the checked catalogue."""
from html import escape as h
import json


def generate(stage):
    base = 'https://coolcode.ca/pipeda-findings/'
    read = lambda name: json.loads((stage/'data'/f'{name}.json').read_text())
    index, trails, issues = read('index'), read('trails'), read('issues')
    urls = [base]
    cards = []
    for trail in trails:
        slug, title, question = (h(trail[k]) for k in ('slug','title','question'))
        path = 'cases/'+slug+'/'
        urls.append(base+path)
        rows = []
        for key in trail['keys']:
            matches = [r for r in index['records'] if r['url'].rstrip('/').split('/')[-1]==key]
            if len(matches)!=1:
                raise ValueError('Review case link '+key)
            r = matches[0]
            notes = issues.get(r['id'],{}).get('issues',[])
            details = ''.join(f'<li><strong>{h(topic)} · {h(outcome)}</strong><p>{h(note)}</p></li>' for topic,outcome,note in notes)
            if details:
                details = '<h3>Editorial issue summaries</h3><ul>'+details+'</ul>'
            date = 'Published '+h(r['published'])
            if r['findingDate']:
                date += ' · Findings dated '+h(r['findingDate'])
            rows.append(f'<article class="paper"><p>{h(r["kind"])} {h(r["id"])} · {date}</p><h2>{h(r["title"])}</h2>{details}<a href="{h(r["url"])}">Read the original document at the Privacy Commissioner’s office ↗</a></article>')
        cards.append(f'<article><h3><a data-trail="{slug}" href="?trail={slug}">{title}</a></h3><p>{question}</p><a href="./{path}">Reading guide · {len(rows)} documents</a></article>')
        folder = stage/path
        folder.mkdir(parents=True)
        (folder/'index.html').write_text(f'''<!doctype html><html lang="en-CA"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · Canadian PIPEDA investigations</title><meta name="description" content="{question} Read selected Canadian privacy findings and original documents."><link rel="canonical" href="{base+path}"><link rel="stylesheet" href="../../style.css"></head>
<body><header><nav><a href="../../">← PIPEDA Findings</a><a href="https://coolcode.ca/">CoolCode.ca</a></nav><div class="hero"><h1>{title}</h1><p>{question}</p></div></header>
<main><p>{h(trail['note'])}</p><p><a href="../../?trail={slug}">Compare these documents and save citations →</a></p>{''.join(rows)}
<p>Selected public records from the Office of the Privacy Commissioner of Canada. Catalogue retrieved {h(index['retrieved'])}. Later publications may change the picture.</p></main></body></html>''')
    (stage/'sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{u}</loc></url>' for u in urls)+'</urlset>')
    return ''.join(cards)
