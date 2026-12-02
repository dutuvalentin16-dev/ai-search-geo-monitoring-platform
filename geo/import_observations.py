"""Normalize authorized local response records. No scraping, network calls or publication."""
import argparse,json
from pathlib import Path
from collections import Counter
from .pipeline import mentions,host,require,ratio


def summarize(records, brands, owned_host):
    require(brands and len({b.casefold() for b in brands})==len(brands) and all(b.strip() for b in brands),'Brand names must be distinct and nonempty')
    seen=set(); result=[]
    for r in records:
        require(isinstance(r,dict) and {'id','engine','status','text','citations'}<=r.keys(),'Invalid observation record')
        require(isinstance(r['id'],str) and r['id'] and r['id'] not in seen,'Duplicate or empty observation ID');seen.add(r['id'])
        require(r['status'] in ('ok','failed') and isinstance(r['text'],str) and isinstance(r['citations'],list),'Invalid observation status or types')
        require(r['status']=='ok' or (not r['text'] and not r['citations']),'Failed observation contains evidence')
        require(isinstance(r['engine'],str) and r['engine'].strip(),'Missing engine label')
        found=mentions(r['text'],brands) if r['status']=='ok' else []
        citations=list(dict.fromkeys(r['citations']));domains=[host(u) for u in citations]
        # Optional human labels, not inferred from generic sentiment words.
        labels=r.get('sentiment',{});require(isinstance(labels,dict) and all(k in found and v in ('positive','neutral','negative','mixed','unclassified') for k,v in labels.items()),'Invalid sentiment labels')
        result.append({'id':r['id'],'engine':r['engine'],'status':r['status'],'mentions':found,'citations':citations,'own_cited':owned_host.lower() in domains,'sentiment':{b:labels.get(b,'unclassified') for b in found}})
    successful=[r for r in result if r['status']=='ok'];tot=sum(len(r['mentions']) for r in successful)
    score=[]
    for b in brands:
        n=sum(b in r['mentions'] for r in successful);pos=[r['mentions'].index(b)+1 for r in successful if b in r['mentions']]
        score.append({'brand':b,'visibility':ratio(n,len(successful)),'share_of_voice':ratio(n,tot),'mean_position':ratio(sum(pos),n),'sentiment_labels':dict(Counter(r['sentiment'][b] for r in successful if b in r['mentions']))})
    return {'mode':'private import','scheduled':len(result),'successful':len(successful),'own_citation_rate':ratio(sum(r['own_cited'] for r in successful),len(successful)),'brands':score,'observations':result}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('jsonl',type=Path);p.add_argument('--brand',action='append',required=True);p.add_argument('--owned-host',required=True);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
    root=Path(__file__).resolve().parents[1];target=args.output.resolve()
    if not target.is_relative_to((root/'private').resolve()):p.error('Output must be under private/')
    rows=[json.loads(line) for line in args.jsonl.read_text(encoding='utf-8').splitlines() if line.strip()]
    result=summarize(rows,args.brand,args.owned_host);target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(result,indent=2)+'\n');print(f'Normalized {len(rows)} private observations.')
if __name__=='__main__':main()
