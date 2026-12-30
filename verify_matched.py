from stats import *
for d in sets:
    _,y=read(d,'TRAIN')
    _,v=read(d,'TEST')
    y=np.searchsorted(np.unique(y),v)
    for m in 'RL':
        for idx,seed in enumerate(seeds):
            p=np.load(f'runs/{d}_{seed}_{m}.npy').astype(float)
            assert np.allclose(p.sum(2),1)
            h=-(p*np.log(p.clip(1e-9))).sum(2)/np.log(p.shape[-1])
            w=np.exp(-3*h)
            pr=np.average(p,axis=0,weights=np.broadcast_to(w[:,:,None],p.shape)).argmax(1)
            scores=[(p.mean(0).argmax(1)==y).mean()*100,(pr==y).mean()*100,np.mean([2*((pr==j)&(y==j)).sum()/((pr==j).sum()+(y==j).sum()) for j in np.unique(y)])]
            assert np.allclose(scores,[data('matched',d,k,m)[idx] for k in ['equal_acc','entropy_acc','entropy_f1']])
    analyze(d)
    print(d,'OK')

