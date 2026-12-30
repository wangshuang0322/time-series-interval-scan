from dataio import *
from model import *
import time
torch.set_num_threads(2)
torch.manual_seed(6)
check=Selective()
probe=torch.randn(4,42,12)
diff=(check(probe)-check(probe,True)).abs().max().item()
assert diff<1e-5
print('torch',torch.__version__,'cpu','max scan error',diff,flush=True)
out=Path('runs');out.mkdir(exist_ok=True)
def metrics(p,y):
    cm=np.zeros((p.shape[1],)*2,int)
    np.add.at(cm,(y,p.argmax(1)),1)
    return [float(cm.trace()/len(y)*100),float((2*cm.diagonal()/(cm.sum(0)+cm.sum(1))).mean())]
def features(a):
    return [encode(torch.tensor(a,dtype=torch.float32),s) for s in (24,12)]
def predict(net,z,mode):
    # Per-scale probabilities and matched equal-weight and entropy predictions.
    if mode=='M':
        ans=[net(f,mode) for f in z]
        probs=torch.stack([l.softmax(-1) for l,i in ans])
        fused,w=fuse(probs)
        return {'E':probs.mean(0),'F':fused,'fine':probs[0],'coarse':probs[1]},ans[0][1],w[0],ans[1][1]
    l,i=net(z[0],mode)
    return {mode:l.softmax(-1)},i,None,None
def experiment(name,seed):
    x,y=read(name,'TRAIN');t,v=read(name,'TEST')
    labels,yi=np.unique(y,return_inverse=True)
    yi=torch.tensor(yi,dtype=torch.long)
    vi=np.searchsorted(labels,v)
    assert (labels[vi]==v).all()
    tr=features(x);te=features(t)
    row={'id':np.arange(1,len(v)+1),'label':v,'true':vi}
    info={'labels':labels.tolist(),'metrics':{},'training':{}}
    for mode in 'PRLHTM':
        start=time.perf_counter()
        torch.manual_seed(seed)
        net=Net(x.shape[1],len(labels))
        opt=torch.optim.AdamW(net.parameters(),lr=.006,weight_decay=.01)
        losses=[]
        for epoch in range(60):
            net.train()
            opt.zero_grad()
            logits=[net(f,mode)[0] for f in (tr if mode=='M' else tr[:1])]
            loss=sum(F.cross_entropy(l,yi) for l in logits)/len(logits)
            assert torch.isfinite(loss)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),1.)
            opt.step()
            losses.append(loss.item())
        net.eval()
        info['training'][mode]=[sum(p.numel() for p in net.parameters() if p.grad is not None),losses]
        with torch.no_grad():
            pred,chosen,w,c2=predict(net,te,mode)
            if mode in 'TM':
                row[mode+'_bands']=[''.join(map(str,i)) for i in chosen.tolist()]
            if mode=='M':
                row['coarse_bands']=[''.join(map(str,i)) for i in c2.tolist()]
                row['fine_weight']=w.numpy()
                torch.save(net.state_dict(),out/f'{name}_{seed}.pt')
            for k,p in pred.items():
                a=p.numpy()
                row[k]=a.argmax(1)
                info['metrics'][k]=metrics(a,vi)
                if k in ('fine','coarse'):
                    for j in range(a.shape[1]):row[k+str(j)]=a[:,j]
            print(name,seed,mode,round(time.perf_counter()-start,2),flush=True)
    with open(out/f'{name}_{seed}.csv','w',newline='') as f:
        wr=csv.writer(f);wr.writerow(row.keys());wr.writerows(zip(*row.values()))
    (out/f'{name}_{seed}.json').write_text(json.dumps(info))
if __name__=='__main__':
    for seed in [11,22,33,44,55]:
        for name in sets:experiment(name,seed)

