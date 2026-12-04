import argparse
from contextlib import contextmanager
try:
    from filelock import FileLock, Timeout   # works on Windows, macOS and Linux (pip install filelock)
except ImportError:
    FileLock = None
import hashlib
import json
import os
import re
import sqlite3
import sys
import time
from pathlib import Path
import pandas as pd
import psycopg
from psycopg import sql
import requests
from dotenv import dotenv_values
import gemini_topics as topics
import gemini_topic_recovery as recovery

@contextmanager
def single_run(path):
    """Stop a second run at the same time (replaces fcntl, which does not exist on Windows)."""
    if FileLock is None:
        yield
        return
    lock=FileLock(str(path),timeout=0)
    try:lock.acquire()
    except Timeout:raise RuntimeError('Topic comparison is already running') from None
    try:yield
    finally:lock.release()


START, END = topics.START_DATE, topics.END_DATE

def load(root):
    sys.path.insert(0,str(root));import config as cfg
    with psycopg.connect(**cfg.pg_connection_config(cfg.PG_DATABASE)) as conn:
        conn.read_only=True
        conn.execute(sql.SQL('SET search_path TO {},public').format(sql.Identifier(cfg.PG_SCHEMA)))
        def query(q):
            c=conn.execute(q,(START,END));return pd.DataFrame(c.fetchall(),columns=[d.name for d in c.description])
        anchors=query('''WITH latest AS (SELECT DISTINCT ON(video_id) video_id,observed_category_id AS category_id FROM trending_snapshots WHERE region IN ('US','CA','GB','AU') AND extraction_date BETWEEN %s::date AND %s::date ORDER BY video_id,extraction_date DESC,extraction_ts_utc DESC NULLS LAST,region) SELECT l.*,c.category_name,v.title,v.tags,v.description FROM latest l JOIN videos v USING(video_id) JOIN categories c ON c.category_id=l.category_id''')
        pairs=query('''SELECT DISTINCT m.listed_video_id,m.control_video_id,m.listed_category_id AS category_id,v.category_id AS control_category_id,v.title,v.tags,v.description FROM control_matches m JOIN videos v ON v.video_id=m.control_video_id WHERE m.matched_date BETWEEN %s::date AND %s::date''')
    with psycopg.connect(**cfg.pg_connection_config(cfg.PG_DATABASE)) as conn:
        conn.read_only=True
        conn.execute(sql.SQL('SET search_path TO {},public').format(sql.Identifier(cfg.PG_SCHEMA)))
        seen={r[0] for r in conn.execute('SELECT DISTINCT video_id FROM trending_snapshots WHERE extraction_date BETWEEN %s::date AND %s::date',(START,END))}
    pairs=pairs[~pairs.control_video_id.isin(seen)].copy()
    counts=anchors.groupby('category_id').size();anchors=anchors[anchors.category_id.isin(counts[counts>50].index)]
    valid=set(zip(anchors.video_id,anchors.category_id))
    pairs=pairs[[ (r.listed_video_id,r.category_id) in valid and r.category_id==r.control_category_id and r.listed_video_id!=r.control_video_id for r in pairs.itertuples() ]].drop_duplicates(['category_id','listed_video_id','control_video_id'])
    rows=[]
    for cid,group in pairs.groupby('category_id'):
        name=anchors.loc[anchors.category_id.eq(cid),'category_name'].iloc[0]
        for role,frame,idcol in [('trending',anchors[anchors.video_id.isin(group.listed_video_id)&anchors.category_id.eq(cid)],'video_id'),('control',group,'control_video_id')]:
            for r in frame.drop_duplicates(idcol).to_dict('records'):
                row={'video_id':r[idcol],'category_id':int(cid),'category_name':name,'role':role}
                for field in ('title','tags','description'):
                    value='' if pd.isna(r[field]) else str(r[field])
                    row[field]=re.sub(r'https?://\S+|\S+@\S+',' ',value)[:18000] if field=='description' else value
                if any(row[k].strip() for k in ('title','tags','description')):rows.append(row)
    return cfg,pd.DataFrame(rows),pairs

def aggregate(pop,labels):
    rows=[]
    for cid,g in pop.groupby('category_id'):
        name=g.category_name.iloc[0]
        groups={role:{r.video_id:labels[(cid,r.video_id)]['topic_label'] for r in g[g.role.eq(role)].itertuples() if labels[(cid,r.video_id)]['topic_label']!='Unclassified'} for role in ('trending','control')}
        t,c=groups['trending'],groups['control']
        assert not set(t)&set(c)
        if not t or not c:
            print(f'Skipping {name}: one group has no classified videos',flush=True)
            continue
        observed=set(t.values())|set(c.values())
        for label in list(topics.CATEGORY_FORMATS[name])+sorted(observed-set(topics.CATEGORY_FORMATS[name])):
            tn=sum(v==label for v in t.values());cn=sum(v==label for v in c.values())
            tp,cp=100*tn/len(t),100*cn/len(c)
            rows.append(dict(category_id=int(cid),category_name=name,topic_label=label,trending_video_count=tn,control_video_count=cn,trending_total=len(t),control_total=len(c),trending_share_pct=tp,control_share_pct=cp,share_gap_pp=tp-cp))
    result=pd.DataFrame(rows)
    if result.empty:raise RuntimeError('No comparable classified groups')
    for _,g in result.groupby('category_id'):
        assert abs(g.trending_share_pct.sum()-100)<1e-8
        assert abs(g.control_share_pct.sum()-100)<1e-8
        assert g.trending_video_count.sum()==g.trending_total.iloc[0]
        assert g.control_video_count.sum()==g.control_total.iloc[0]
    return result.sort_values(['category_name','share_gap_pp'],ascending=[True,False])

def run(root,validate_only=False,max_new=None):
    root=Path(root).resolve();cfg,pop,pairs=load(root)
    print(pop.groupby(['category_name','role']).size().to_string(),flush=True)
    env=dotenv_values(root/'inf.env');model=env.get('GEMINI_MODEL') or 'gemini-3.5-flash-lite'
    key=env.get('GEMINI_API_KEY') or env.get('GOOGLE_API_KEY') or os.getenv('GEMINI_API_KEY')
    state=cfg.OUTPUT_DIR/'classification_state';state.mkdir(parents=True,exist_ok=True)
    records=[]
    for r in pop.drop_duplicates(['category_id','video_id']).to_dict('records'):
        item={k:r[k] for k in ('video_id','category_name','title','tags','description')}
        item['description']=re.sub(r'https?://\S+|\S+@\S+',' ',item['description'])[:18000]
        cachekey=hashlib.sha256(json.dumps([topics.VERSION,model,topics.FORMATS,item],sort_keys=True,ensure_ascii=False).encode()).hexdigest()
        records.append((r['category_id'],item,cachekey))
    with single_run(state/'topic_comparison.lock'):
        with sqlite3.connect(state/'gemini_topics.sqlite',timeout=30) as db:
            saved={k:json.loads(v) for k,v in db.execute('SELECT cache_key,result FROM classifications')}
            original_keys={}
            updated=[]
            for cid,item,k in records:
                prior=saved.get(k)
                if prior is None or prior.get('topic_label')=='Unclassified' or prior.get('needs_review'):
                    newkey=hashlib.sha256(json.dumps([recovery.VERSION,model,k,recovery.SYSTEM],sort_keys=True).encode()).hexdigest()
                    original_keys[newkey]=prior
                    k=newkey
                updated.append((cid,item,k))
            records=updated
            pending=[r for r in records if r[2] not in saved]
            print(f'Records: {len(records)}; reusable: {len(records)-len(pending)}; new or unresolved to review: {len(pending)}',flush=True)
            if validate_only:return None
            if max_new is not None:pending=pending[:max_new]
            if pending and not key:raise RuntimeError('Missing GEMINI_API_KEY (needed only to classify videos that are not saved yet; max_new=0 never calls Gemini)')
            with requests.Session() as session:
                for i in range(0,len(pending),3):
                    chunk=pending[i:i+3];batch=[r[1] for r in chunk]
                    local={}
                    for cid,item,k in chunk:
                        prior=original_keys.get(k)
                        if prior and prior.get('reason')=='Evidence could not be verified':
                            repaired=recovery.validate([dict(prior)], [item])[0]
                            if repaired.get('topic_label')!='Unclassified' and not repaired.get('needs_review'):local[item['video_id']]=repaired
                    remaining=[item for item in batch if item['video_id'] not in local]
                    result=list(local.values())+(recovery.generate(session,key,model,remaining) if remaining else [])
                    uncertain={r['video_id'] for r in result if r['topic_label']=='Unclassified' or r['needs_review']}
                    if uncertain:
                        review=recovery.generate(session,key,model,[r for r in batch if r['video_id'] in uncertain],True)
                        update={r['video_id']:r for r in review};result=[update.get(r['video_id'],r) for r in result]
                    byid={r['video_id']:r for r in result}
                    for cid,item,k in chunk:
                        r=byid[item['video_id']]
                        if r['needs_review']:r['topic_label']='Unclassified'
                        db.execute('INSERT OR REPLACE INTO classifications VALUES (?,?)',(k,json.dumps(r,ensure_ascii=False)));saved[k]=r
                    db.commit();print(f'Completed {min(i+3,len(pending))}/{len(pending)} new classifications',flush=True);time.sleep(1)
            if any(k not in saved for _,_,k in records):
                print('Progress saved; final CSV not exported.',flush=True);return None
            labels={(cid,item['video_id']):saved[k] for cid,item,k in records}
            result=aggregate(pop,labels)
            out=cfg.OUTPUT_DIR/'analysis';out.mkdir(parents=True,exist_ok=True)
            target=out/'performance_topics_trending_vs_controls_core4.csv'
            temp=target.with_suffix('.tmp');result.to_csv(temp,index=False);temp.replace(target)
            print(f'Saved {len(result)} rows: {target}',flush=True)
            return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',required=True);p.add_argument('--validate-only',action='store_true');p.add_argument('--max-new',type=int);args=p.parse_args();run(args.root,args.validate_only,args.max_new)
