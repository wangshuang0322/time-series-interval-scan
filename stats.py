from analyze import *
def data(file,d,k,m=None):
    a=np.array([float(r[k]) for r in csv.DictReader(open(file+'.csv')) if r['dataset']==d and (not m or r['mode']==m)])
    assert len(a)==5
    return a
if __name__=='__main__':
    for d in sets:
        a,b,c,ex,per=analyze(d)
        print(d)
        for k in ['natural','fixed','fine_variety','coarse_variety','fine_change_pct','coarse_change_pct']:
            print(k,round(data('routes',d,k).mean(),3))
        for k in ['R','L']:
            v=data('matched',d,'entropy_acc',k)
            print(k,v.round(2),round(v.mean(),3),round(data('matched',d,'equal_acc',k).mean(),3),round(data('matched',d,'entropy_f1',k).mean(),4))
        print('F - L2', (a[:,6,0]-v).round(3))
        print('band r',data('bands',d,'correlation').round(3),data('bands',d,'correlation').mean())
        print('params',[(k,v[0]) for k,v in json.load(open('runs/'+d+'_11.json'))['training'].items()])
        print('entropy changes',int(c[:,4].sum()),int(c[:,5].sum()),'corr',c[:,3].mean())
        print('E F disagree',sum(r['E']!=r['F'] for s in seeds for r in csv.DictReader(open(f'runs/{d}_{s}.csv'))))

