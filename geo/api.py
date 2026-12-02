"""Read-only canonical synthetic reporting API."""
from functools import lru_cache
from typing import Optional, Literal
from fastapi import FastAPI, Query, HTTPException
from .pipeline import canonical, metrics, BRANDS
app=FastAPI(title='AI Search & GEO Intelligence',version='1.0.0')
@lru_cache(maxsize=1)
def snapshot():return canonical()
@app.get('/health')
def health():return {'status':'ok','mode':'synthetic demo'}
@app.get('/v1/visibility')
def visibility(engine:Optional[str]=None,topic:Optional[str]=None):
    rows=[r for r in snapshot()['observations'] if (not engine or r['engine']==engine) and (not topic or r['topic']==topic)]
    return [{'brand':b,**metrics(rows,b)} for b in BRANDS]
@app.get('/v1/gsc')
def gsc(surface:Literal['search_ai','discover_ai']='search_ai',dimension:Literal['date','page','country','device']='date'):
    if dimension not in snapshot()['gsc'][surface]:raise HTTPException(422,'Dimension unavailable for this surface')
    return {'surface':surface,'dimension':dimension,'rows':snapshot()['gsc'][surface][dimension]}
@app.get('/v1/observations')
def observations(engine:Optional[str]=None,offset:int=Query(0,ge=0),limit:int=Query(50,ge=1,le=200)):
    rows=[r for r in snapshot()['observations'] if not engine or r['engine']==engine]
    return {'total':len(rows),'items':rows[offset:offset+limit]}
@app.get('/v1/query-groups')
def groups():return snapshot()['groups']
@app.get('/v1/referrals')
def referrals():return snapshot()['referrals']
