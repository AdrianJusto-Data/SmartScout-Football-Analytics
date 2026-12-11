"""OD003 event-only candidate; never substitutes minutes or activates M1."""
import numpy as np
import json, zipfile, hashlib, sys
KEY=('source','season','competition_id','team_id','player_id')
COUNTS=('goals','assists','shots','shots_on_target','passes','accurate_passes','crosses','interceptions','fouls','cards')
FEATURES=tuple(k+'_per100_events' for k in COUNTS)+('shot_accuracy','conversion','pass_accuracy')
TRAIN={524,412,426}
def prepare(rows):
    seen=set(); out=[]
    for r in rows:
        k=tuple(r[x] for x in KEY)
        if k in seen: raise ValueError('duplicate key')
        seen.add(k)
        if r['position_group'] not in ('DF','MD','FW') or r['accepted_events']<250: continue
        c=[r[x] for x in COUNTS[:-1]]+[r['yellow_cards']+r['red_cards']]
        if any(type(x) is not int or x<0 for x in c) or not c[0]<=c[3]<=c[2] or c[5]>c[4] or c[6]>c[4]: raise ValueError('counts')
        if not c[2] or not c[4]: continue
        v=[100*x/r['accepted_events'] for x in c]+[c[3]/c[2],c[0]/c[2],c[5]/c[4]]
        out.append((k,r['position_group'],v))
    return sorted(out)
def average_ranks(x):
    """Average one-based ranks for finite, nonempty feature columns; ties share rank."""
    order=np.argsort(x,kind='stable')
    s=x[order]
    starts=np.r_[0,np.flatnonzero(s[1:]!=s[:-1])+1]
    ends=np.r_[starts[1:],len(s)]
    out=np.empty(len(s),dtype=float)
    out[order]=np.repeat((starts+ends+1)/2,ends-starts)
    return out
def rank(prepared, reference, model='M2', weights=None, top_k=10):
    if type(top_k) is not int or top_k <= 0: raise ValueError('top_k')
    ref=next(x for x in prepared if x[0]==reference)
    if model not in ('M2','M3','M4'): raise ValueError('model')
    pool=[x for x in prepared if x[0][2] in TRAIN and (model=='M2' or x[1]==ref[1])]
    if not pool: raise ValueError('empty training cohort')
    X=np.array([x[2] for x in pool]); lo=X.min(0); span=X.max(0)-lo
    active=span>0
    if model=='M3':
        # Experimental shrinkage toward uniform weights, not calibrated production weights.
        R=np.array([average_ranks(X[:,i]) for i in range(X.shape[1])]).T
        R=R-R.mean(0); n=np.linalg.norm(R,axis=0); R=R/np.where(n>0,n,1)
        corr=np.abs(R.T@R); w=1/(1+corr.sum(0)-np.diag(corr)); w=w/w.sum(); w=.5*w+.5/len(w)
    elif model=='M4':
        w=np.asarray(weights,dtype=float)
        if w.shape!=(len(FEATURES),) or not np.isfinite(w).all() or (w<0).any(): raise ValueError('weights')
    else: w=np.ones(len(FEATURES))
    if not np.isfinite(w).all() or not (w[active]>0).any(): raise ValueError('weights')
    w=np.where(active,w,0.0)
    w=w/w.max()
    active &= w>0
    if active.sum()<3: raise ValueError('insufficient features')
    scale=np.sqrt(w[active]); A=np.clip((X[:,active]-lo[active])/span[active],0,1)*scale
    q=np.clip((np.array(ref[2])[active]-lo[active])/span[active],0,1)*scale
    norm=np.linalg.norm(A,axis=1); qn=np.linalg.norm(q)
    if not np.isfinite(norm).all() or not np.isfinite(qn): raise ValueError('nonfinite norm')
    if not qn: return []
    scores=A@q/np.where(norm>0,norm,1)/qn
    if not np.isfinite(scores).all(): raise ValueError('nonfinite score')
    return sorted([(x[0],float(np.clip(s,0,1))) for x,s,n in zip(pool,scores,norm) if n>0 and x[0][-1]!=reference[-1]],key=lambda x:(-x[1],x[0]))[:top_k]
def evaluate(path):
    raw=open(path,'rb').read(); assert hashlib.sha256(raw).hexdigest()=='126bd379123180b72787d8836c1d0370499af04fd812a5b013e7bb5f068f4dbb'
    with zipfile.ZipFile(path) as z: rows=json.loads(z.read('derived.json'))['rows']
    p=prepare(rows); results={}
    for role in ('DF','MD','FW'):
        q=[x for x in p if x[1]==role and x[0][2] not in TRAIN]; vals=[]
        for k,_,_ in q:
            a=rank(p,k,'M2'); b=rank(p,k,'M3'); c=rank(p,k,'M4',np.ones(13)); d=rank(p,k,'M4',[2,2,2,2,1,1,1,1,1,1,1,1,1]); assert all(len(x)==10 for x in (a,b,c,d)); assert all(0<=s<=1 for x in (a,b,c,d) for _,s in x)
            overlap=lambda x,y:len({k for k,s in x}&{k for k,s in y})/10
            vals.append([overlap(a,b),overlap(b,c),overlap(c,d)])
        results[role]={'queries':len(q),'mean_overlap':np.mean(vals,axis=0).tolist()}
    print(json.dumps({'profiles':len(p),'results':results},indent=2))
if __name__=='__main__': evaluate(sys.argv[1])
