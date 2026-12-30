"""Supplementary two-scale matched controls, fixed bands and two traversals."""
from train import *
from analyze import seeds
with open('matched.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['dataset','seed','mode','equal_acc','entropy_acc','entropy_f1','loss_first','loss_final'])
    for d in sets:
        x,y=read(d,'TRAIN');t,v=read(d,'TEST')
        labs,yi=np.unique(y,return_inverse=True);yi=torch.tensor(yi,dtype=torch.long)
        tr=features(x);te=features(t);vi=np.searchsorted(labs,v)
        for seed in seeds:
            for mode in ['R','L']:
                torch.manual_seed(seed)
                net=Net(x.shape[1],len(labs))
                opt=torch.optim.AdamW(net.parameters(),lr=.006,weight_decay=.01)
                losses=[]
                for epoch in range(60):
                    opt.zero_grad()
                    loss=sum(F.cross_entropy(net(z,mode)[0],yi) for z in tr)/2
                    loss.backward()
                    torch.nn.utils.clip_grad_norm_(net.parameters(),1.)
                    opt.step()
                    losses.append(loss.item())
                net.eval()
                with torch.no_grad():
                    pp=torch.stack([net(z,mode)[0].softmax(1) for z in te])
                    pred=fuse(pp)[0]
                    w.writerow([d,seed,mode,metrics(pp.mean(0).numpy(),vi)[0],*metrics(pred.numpy(),vi),losses[0],losses[-1]])
                    np.save(out/f'{d}_{seed}_{mode}.npy',pp.numpy())
                f.flush()
                print(d,seed,mode,flush=True)
