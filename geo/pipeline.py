"""Reproducible, source-separated AI search reporting. No network calls."""
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlsplit
import csv, io, json, random, re, sqlite3

ROOT = Path(__file__).resolve().parents[1]
BRANDS = ('Aster Workspace', 'Cobalt Desk', 'Juniper Office', 'Northstar Furnishings')
OWN = 'aster.example.test'
ENGINES = ('ChatGPT', 'Gemini', 'Perplexity', 'Google AI Mode', 'Google AI Overviews')
TOPICS = ('Ergonomics', 'Small spaces', 'Buying guides', 'Sustainable materials')
PAGES = ('/guides/ergonomic-desks', '/guides/small-offices', '/desks', '/materials', '/guides/standing-desks', '/chairs', '/guides/budget', '/about')
START = date(2026, 11, 1)
DAYS = 30


def require(ok, message):
    if not ok:
        raise ValueError(message)


def ratio(n, d):
    return n / d if d else None


def host(url):
    p = urlsplit(url)
    require(p.scheme in ('http', 'https') and p.hostname and not p.username and not p.password, 'Invalid citation URL')
    return p.hostname.lower().rstrip('.')


def mentions(text, brands=BRANDS):
    """Literal brand matching with boundaries; positions are order of first mention, not rankings."""
    found = []
    for brand in brands:
        m = re.search(r'(?<!\w)' + re.escape(brand) + r'(?!\w)', text, flags=re.I)
        if m:
            found.append((m.start(), brand))
    return [b for _, b in sorted(found)]


def normalize_gsc(content, dimension):
    """Accept one English CSV export table at a time; no joining marginal distributions."""
    columns = {'date': ('Date',), 'page': ('Top pages', 'Page', 'Pages'), 'country': ('Country', 'Countries', 'Top countries'), 'device': ('Device', 'Devices')}
    require(dimension in columns, 'Unsupported dimension')
    reader = csv.DictReader(io.StringIO(content.lstrip('\ufeff'), newline=''))
    headers = reader.fieldnames or []
    dim = next((x for x in columns[dimension] if x in headers), None)
    require(dim and 'Clicks' in headers and 'Impressions' in headers, 'Missing required English columns')
    require(len(headers) == len(set(headers)), 'Duplicate CSV headers')
    result = []
    keys = set()
    for r in reader:
        require(None not in r and all(v is not None for v in r.values()), 'Malformed CSV row')
        key = r[dim].strip()
        require(key and key not in keys, 'Missing or duplicate dimension value')
        keys.add(key)
        if dimension == 'date':
            require(date.fromisoformat(key).isoformat() == key, 'Expected ISO date')
        if dimension == 'page':
            host(key)
        def count(k):
            s = r[k].strip()
            require(bool(re.fullmatch(r'[0-9]+', s)), 'Counts must be nonnegative integers; missing is not zero')
            return int(s)
        c, i = count('Clicks'), count('Impressions')
        require(c <= i, 'Clicks exceed impressions')
        result.append({'key': key, 'clicks': c, 'impressions': i, 'ctr': ratio(c, i)})
    require(bool(result), 'Empty report')
    return result


def generate():
    rng = random.Random(20261201)
    runs = []
    prompts = []
    for ti, topic in enumerate(TOPICS):
        for k, intent in enumerate(('Informational', 'Comparison', 'Commercial')):
            prompts.append({'id': f'P{ti*3+k+1:02}', 'topic': topic, 'intent': intent, 'text': f'What are good {topic.lower()} options for a home office? ({intent.lower()} focus)'})
    sources = [('review.example.test','Editorial'), ('community.example.test','Community'), ('reference.example.test','Reference')]
    for offset in range(DAYS):
        day = (START + timedelta(days=offset)).isoformat()
        for engine in ENGINES:
            for prompt in prompts:
                for repeat in range(2):
                    # Failures are retained and excluded from visibility denominators.
                    success = rng.random() >= .025
                    pool = list(BRANDS)
                    rng.shuffle(pool)
                    picked = [b for b in pool if rng.random() < (.48 + offset*.004 if b == BRANDS[0] else .48)] if success else []
                    text = ' ; '.join(f'{b} is one option to compare.' for b in picked) or ('No specific brands in this sample.' if success else '')
                    cites = []
                    if success:
                        if rng.random() < .32:
                            cites.append('https://' + OWN + PAGES[(int(prompt['id'][1:])-1) % len(PAGES)])
                        for b in picked:
                            if b != BRANDS[0] and rng.random() < .48:
                                cites.append('https://' + b.lower().replace(' ', '-') + '.example.test/guide')
                        for domain, kind in sources:
                            if rng.random() < .4:
                                cites.append('https://' + domain + '/office-guide')
                        rng.shuffle(cites)
                    runs.append({'id': f'R{len(runs)+1:05}', 'day':day, 'engine':engine, 'prompt':prompt['id'], 'repeat':repeat+1, 'status':'ok' if success else 'failed', 'text':text, 'citations':cites})
    gsc = {}
    for surface in ('search_ai', 'discover_ai'):
        dates=[]; pages=[]
        for offset in range(DAYS):
            day=(START+timedelta(days=offset)).isoformat(); i=rng.randint(400,2200) if surface=='search_ai' else rng.randint(40,400)
            c=int(i*rng.uniform(.012,.065)); dates.append({'key':day,'impressions':i,'clicks':c})
        # Independent page-grain table: sums may exceed property-level totals.
        for idx,page in enumerate(PAGES):
            i=rng.randint(900,9000) if surface=='search_ai' else rng.randint(100,1100)
            c=int(i*(.008 if idx in (1,4) else rng.uniform(.025,.065)))
            pages.append({'key':'https://'+OWN+page,'impressions':i,'clicks':c})
        # Marginal country/device distributions preserve property totals in this fixture.
        # Real exported tables may be truncated; do not assume reconciliation in production.
        def split_counts(keys, weights):
            c=sum(r['clicks'] for r in dates);i=sum(r['impressions'] for r in dates)
            # Split clicks and non-click impressions separately to preserve bounds.
            n=i-c; result=[];used_c=used_n=0
            for k,w in zip(keys[:-1],weights[:-1]):
                cc=int(c*w);nn=int(n*w);used_c+=cc;used_n+=nn
                result.append({'key':k,'clicks':cc,'impressions':cc+nn})
            result.append({'key':keys[-1],'clicks':c-used_c,'impressions':i-used_c-used_n})
            return result
        if surface=='discover_ai':
            pages=split_counts(tuple('https://'+OWN+p for p in PAGES),(.18,.16,.15,.13,.12,.10,.09,.07))
        gsc[surface]={'date':dates,'page':pages,'country':split_counts(('Romania','Germany','United Kingdom','Other'),(.38,.26,.23,.13))}
        if surface=='search_ai':gsc[surface]['device']=split_counts(('Mobile','Desktop','Tablet'),(.62,.34,.04))
    groups=[{'topic':t,'impressions':rng.randint(400,3000),'share_band':band} for t,band in zip(TOPICS,('40–60%','0–20%','20–40%','20–40%'))]
    referrals=[]
    for day in range(DAYS):
        for engine in ('ChatGPT','Gemini','Perplexity'):
            sessions=rng.randint(3,55); conv=rng.randint(0,sessions//8)
            referrals.append({'day':(START+timedelta(days=day)).isoformat(),'source':engine,'sessions':sessions,'conversions':conv,'revenue_cents':conv*rng.randint(3000,12000)})
    return {'prompts':prompts,'runs':runs,'gsc':gsc,'groups':groups,'referrals':referrals}


def build(raw):
    """SQLite joins only within compatible grains; no link between synthetic prompts and Google queries."""
    prompts={p['id']:p for p in raw['prompts']}
    require(len(prompts)==len(raw['prompts']), 'Duplicate prompt ID')
    con=sqlite3.connect(':memory:'); con.row_factory=sqlite3.Row
    try:
        con.executescript('''PRAGMA foreign_keys=ON;
        CREATE TABLE run(id TEXT PRIMARY KEY, day TEXT, engine TEXT, prompt TEXT, repeat INTEGER, status TEXT, UNIQUE(day,engine,prompt,repeat));
        CREATE TABLE mention(run TEXT REFERENCES run(id), brand TEXT, position INTEGER, PRIMARY KEY(run,brand));
        CREATE TABLE citation(run TEXT REFERENCES run(id), url TEXT, domain TEXT, own INTEGER, position INTEGER, PRIMARY KEY(run,url));''')
        for r in raw['runs']:
            require(r['engine'] in ENGINES and r['prompt'] in prompts and r['status'] in ('ok','failed'), 'Invalid observation dimensions')
            require(r['status']=='ok' or (not r['text'] and not r['citations']), 'Failed runs must not contain observations')
            con.execute('INSERT INTO run VALUES (?,?,?,?,?,?)',(r['id'],r['day'],r['engine'],r['prompt'],r['repeat'],r['status']))
            if r['status']=='ok':
                con.executemany('INSERT INTO mention VALUES (?,?,?)',[(r['id'],b,i) for i,b in enumerate(mentions(r['text']),1)])
                unique=list(dict.fromkeys(r['citations']))
                con.executemany('INSERT INTO citation VALUES (?,?,?,?,?)',[(r['id'],u,host(u),int(host(u)==OWN),i) for i,u in enumerate(unique,1)])
        observations=[]
        for r in con.execute('SELECT * FROM run ORDER BY id'):
            m=[dict(x) for x in con.execute('SELECT brand,position FROM mention WHERE run=? ORDER BY position',(r['id'],))]
            c=[dict(x) for x in con.execute('SELECT url,domain,own,position FROM citation WHERE run=? ORDER BY position',(r['id'],))]
            observations.append({**dict(r),'topic':prompts[r['prompt']]['topic'],'mentions':m,'citations':c})
        base={'scheduled':len(observations),'successful':con.execute("SELECT COUNT(*) FROM run WHERE status='ok'").fetchone()[0], 'mentions':con.execute('SELECT COUNT(*) FROM mention').fetchone()[0], 'citations':con.execute('SELECT COUNT(*) FROM citation').fetchone()[0], 'own_mentions':con.execute('SELECT COUNT(*) FROM mention WHERE brand=?',(BRANDS[0],)).fetchone()[0], 'own_cited_answers':con.execute('SELECT COUNT(DISTINCT run) FROM citation WHERE own=1').fetchone()[0]}
    finally:con.close()
    data={'meta':{'mode':'synthetic demo','period':['2026-11-01','2026-11-30'],'own_brand':BRANDS[0],'own_domain':OWN,'brands':list(BRANDS),'engines':list(ENGINES),'topics':list(TOPICS)},'baseline':base,'prompts':raw['prompts'],'observations':observations,'gsc':raw['gsc'],'groups':raw['groups'],'referrals':raw['referrals']}
    validate(data);return data


def metrics(rows, brand):
    ok=[r for r in rows if r['status']=='ok']
    positions=[m['position'] for r in ok for m in r['mentions'] if m['brand']==brand]
    all_mentions=sum(len(r['mentions']) for r in ok)
    return {'scheduled':len(rows),'successful':len(ok),'mentions':len(positions),'visibility':ratio(len(positions),len(ok)), 'share_of_voice':ratio(len(positions),all_mentions),'average_position':ratio(sum(positions),len(positions)), 'citation_rate':ratio(sum(any(c['own'] for c in r['citations']) for r in ok),len(ok)) if brand==BRANDS[0] else None}


def validate(d):
    rows=d['observations'];b=d['baseline'];ok=[r for r in rows if r['status']=='ok']
    require(len({r['id'] for r in rows})==len(rows)==b['scheduled'],'Observation grain')
    require(len({(r['day'],r['engine'],r['prompt'],r['repeat']) for r in rows})==len(rows),'Repeated observation key')
    require(len(ok)==b['successful'] and all(not r['mentions'] and not r['citations'] for r in rows if r['status']!='ok'),'Success denominator')
    require(sum(len(r['mentions']) for r in ok)==b['mentions'] and sum(len(r['citations']) for r in ok)==b['citations'],'Mention/citation totals')
    require(all(len({m['brand'] for m in r['mentions']})==len(r['mentions']) and [m['position'] for m in r['mentions']]==list(range(1,len(r['mentions'])+1)) for r in ok),'Mention ordering')
    require(all(len({c['url'] for c in r['citations']})==len(r['citations']) and all(c['domain']==host(c['url']) and c['own']==int(c['domain']==OWN) for c in r['citations']) for r in ok),'Citation identity')
    m=metrics(rows,BRANDS[0]);require(m['mentions']==b['own_mentions'] and sum(any(c['own'] for c in r['citations']) for r in ok)==b['own_cited_answers'],'Own brand totals')
    for tables in d['gsc'].values():
        for table in tables.values():
            require(len({r['key'] for r in table})==len(table) and all(0<=r['clicks']<=r['impressions'] for r in table),'GSC table integrity')
    require(all(g['share_band'] in ('0–20%','20–40%','40–60%','60–80%','80–100%') and g['impressions']>100 for g in d['groups']),'Query group bands')
    require(all(0<=r['conversions']<=r['sessions'] and r['revenue_cents']>=0 for r in d['referrals']),'Referral metrics')
    return True


def canonical():return build(generate())


def render(data, output):
    require(data==canonical(),'Public export requires canonical synthetic data')
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    payload=json.dumps(data,ensure_ascii=True,sort_keys=True,separators=(',',':'))
    (output/'snapshot.json').write_text(payload+'\n',encoding='utf-8')
    (output/'index.html').write_text((ROOT/'web/index.html').read_text(encoding='utf-8').replace('/*__DATA__*/',payload.replace('<','\\u003c')),encoding='utf-8')
    for surface,tables in data['gsc'].items():
        for dimension,rows in tables.items():
            with (output/f'{surface}_{dimension}.csv').open('w',newline='',encoding='utf-8') as file:
                w=csv.DictWriter(file,fieldnames=['key','clicks','impressions'],lineterminator='\n');w.writeheader();w.writerows(rows)
    return data['baseline']

if __name__=='__main__':print(render(canonical(),ROOT/'docs'))
