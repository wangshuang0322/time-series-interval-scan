"""Frozen-checkpoint intervention. Change only the inference-time band choice."""
from analyze import *
from model import *
torch.set_num_threads(2)
def nn1(x,y,t,v):
    a=x.reshape(len(x),-1);b=t.reshape(len(t),-1)
    idx=((a*a).sum(1)-2*b@a.T).argmin(1)
    return 100*(y[idx]==v).mean()
with torch.no_grad(),open('routes.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['dataset','seed','fine_mode','coarse_mode','fine_variety','coarse_variety','natural','fixed','fine_change_pct','coarse_change_pct','raw_1nn'])
    for d in sets:
        x,y=read(d,'TRAIN');t,v=read(d,'TEST')
        labs=np.unique(y)
        for seed in seeds:
            m=Net(x.shape[1],len(labs))
            m.load_state_dict(torch.load(f'runs/{d}_{seed}.pt',map_location='cpu',weights_only=True))
            m.eval()
            natural=[];fixed=[];modes=[];variety=[];change=[]
            for l in (24,12):
                _,train_ids=m(encode(torch.Tensor(x),l),'M')
                mode=Counter(map(tuple,train_ids.tolist())).most_common(1)[0][0]
                modes.append(''.join(map(str,mode)))
                h=encode(torch.Tensor(t),l)
                p,ids=m(h,'M')
                variety.append(len(set(map(tuple,ids.tolist()))))
                fixed_ids=torch.tensor(mode).expand(len(t),-1)
                change.append(float((ids!=fixed_ids).any(1).float().mean()*100))
                q,_=m(h,'M',override=fixed_ids)
                natural.append(p.softmax(1));fixed.append(q.softmax(1))
            pred=[fuse(torch.stack(ps))[0].argmax(1).numpy() for ps in [natural,fixed]]
            assert np.array_equal(pred[0],[int(r['F']) for r in csv.DictReader(open(f'runs/{d}_{seed}.csv'))])
            w.writerow([d,seed,*modes,*variety,*[100*np.mean(labs[a]==v) for a in pred],*change,nn1(x,y,t,v)])
