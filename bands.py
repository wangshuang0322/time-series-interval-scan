from analyze import *
from model import *
torch.set_num_threads(2)
def fisher(d):
    x,y=read(d,'TRAIN')
    z=encode(torch.Tensor(x),24)[...,:-2].flatten(2).numpy()
    top=bot=0
    for c in np.unique(y):
        a=z[y==c]
        top=top+len(a)*((a.mean(0)-z.mean(0))**2).sum(1)
        bot=bot+((a-a.mean(0))**2).sum((0,2))
    return top/(bot+1e-12)
with open('bands.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['dataset','seed','correlation',*['ratio'+str(j) for j in range(6)],*['rate'+str(j) for j in range(6)]])
    for d in sets:
        score=fisher(d)
        for seed,b in zip(seeds,analyze(d)[1]):
            w.writerow([d,seed,np.corrcoef(score,b)[0,1],*score,*b])
