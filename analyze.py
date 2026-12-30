from dataio import *
from collections import Counter
seeds=[11,22,33,44,55]
methods='PRLHTEF'
def analyze(d):
    runs=[];freq=[];extra=[];per=[];cases=[]
    for s in seeds:
        stem=Path('runs')/f'{d}_{s}'
        info=json.load(open(stem.with_suffix('.json')))
        rows=list(csv.DictReader(open(stem.with_suffix('.csv'))))
        n=len(info['labels'])
        y=np.array([int(r['true']) for r in rows])
        p={m:np.array([int(r[m]) for r in rows]) for m in list(methods)+['fine','coarse']}
        a=np.array([[[float(r[k+str(i)]) for i in range(n)] for r in rows] for k in ('fine','coarse')])
        ent=-(a*np.log(a.clip(1e-9))).sum(2)/np.log(n)
        wf=1/(1+np.exp(3*(ent[0]-ent[1])))
        assert np.allclose(wf,[float(r['fine_weight']) for r in rows],atol=1e-6)
        assert np.array_equal((a[0]*wf[:,None]+a[1]*(1-wf[:,None])).argmax(1),p['F'])
        for m,pr in p.items():
            acc=(pr==y).mean()*100
            f1=np.mean([2*((pr==i)&(y==i)).sum()/((pr==i).sum()+(y==i).sum()) for i in range(n)])
            assert np.allclose([acc,f1],info['metrics'][m])
        runs.append([info['metrics'][k] for k in methods])
        counts=Counter(r['T_bands'] for r in rows)
        freq.append([100*sum(str(i) in r['T_bands'] for r in rows)/len(rows) for i in range(6)])
        delta=(p['fine']==y).astype(int)-(p['coarse']==y).astype(int)
        corr=np.corrcoef(ent[1]-ent[0],delta)[0,1] if delta.std() else float('nan')
        u=((p['E']!=y)&(p['F']==y));v=((p['E']==y)&(p['F']!=y))
        extra.append([len(counts),100*max(counts.values())/len(rows),wf.mean(),corr,u.sum(),v.sum(),(p['fine']!=p['coarse']).sum()])
        for i in np.where(u|v)[0]:
            cases.append([s,i+1,int(y[i]),int(p['E'][i]),int(p['F'][i]),float(wf[i]),a[:,i].tolist()])
        per.append([s,*[float(info['metrics'][k][0]) for k in methods]])
    runs=np.array(runs)
    return runs,np.array(freq),np.array(extra),cases,per
if __name__=='__main__':
    with open('summary.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['dataset','seed',*methods,'routes','top_route_pct','fine_weight','correlation','corrected','new_errors','disagree'])
        for d in sets:
            a,b,c,ex,per=analyze(d)
            print(d)
            print(np.c_[a.mean(0)[:,0],a.std(0,ddof=1)[:,0],a.mean(0)[:,1]].round(4))
            print(b.mean(0).round(2),c.round(3),np.nanmean(c,0).round(3),ex[:1])
            for r,q in zip(per,c):w.writerow([d,*r,*q])
            for i,j in ['RL','PL','LT','HT','TE','EF','RF']:
                delta=a[:,methods.index(j),0]-a[:,methods.index(i),0]
                print(i+j,round(delta.mean(),3),sum(delta>0),sum(delta==0),sum(delta<0))

