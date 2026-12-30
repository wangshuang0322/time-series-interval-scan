"""Small Mamba-style sequence block. Pure PyTorch, no external scan kernel."""
import torch,math
from torch import nn
from torch.nn import functional as F
def encode(x,L):
    x=F.adaptive_avg_pool1d(x,L)
    z=(x-x.amin(-1,keepdim=True))/(x.amax(-1,keepdim=True)-x.amin(-1,keepdim=True)).clamp_min(1e-6)
    a=torch.acos(z.clamp(0,1))
    lag=torch.arange(6)*(L//12)
    i=torch.round((L-1-lag[:,None])*torch.linspace(0,1,7)).long()
    j=i+lag[:,None]
    pixels=(a[:,:,i]+a[:,:,j]).cos().permute(0,2,3,1)
    coords=torch.stack([i,j],-1).float()/(L-1)
    return torch.cat([pixels,coords.expand(len(x),-1,-1,-1)],-1)
class Selective(nn.Module):
    def __init__(self,d=12,h=16,n=4):
        super().__init__()
        self.norm=nn.LayerNorm(d)
        self.mix=nn.Linear(d,2*h)
        self.conv=nn.Conv1d(h,h,3,padding=2,groups=h)
        self.bc=nn.Linear(h,2*n,bias=False)
        self.step=nn.Linear(h,h)
        nn.init.constant_(self.step.bias,-2.8)
        self.logA=nn.Parameter(torch.arange(1,n+1.).log().repeat(h,1))
        self.D=nn.Parameter(torch.ones(h))
        self.proj=nn.Linear(h,d)
    def forward(self,x,reference=False):
        u,z=self.mix(self.norm(x)).chunk(2,-1)
        u=F.silu(self.conv(u.transpose(1,2))[:,:,:x.size(1)].transpose(1,2))
        b,c=self.bc(u).chunk(2,-1)
        dt=F.softplus(self.step(u)).clamp(max=.25)
        loga=-dt.unsqueeze(-1)*self.logA.exp().clamp(max=5)
        q=(dt*u).unsqueeze(-1)*b.unsqueeze(2)
        if reference:
            h=0; states=[]
            for t in range(x.size(1)):
                h=loga[:,t].exp()*h+q[:,t]
                states.append(h)
            states=torch.stack(states,1)
        else:
            # Parallel evaluation of h[t] = a[t]*h[t-1]+q[t], h[-1]=0.
            r=loga.cumsum(1).exp()
            states=r*(q/r).cumsum(1)
        out=(states*c.unsqueeze(2)).sum(-1)+self.D*u
        return x+self.proj(out*F.silu(z))
class Net(nn.Module):
    def __init__(self,channels,classes):
        super().__init__()
        self.emb=nn.Linear(channels+2,12)
        self.ssm=Selective()
        self.head=nn.Sequential(nn.LayerNorm(12),nn.Flatten(),nn.Dropout(.15),nn.Linear(42*12,classes))
        self.gate=nn.Sequential(nn.Linear((channels+2)*7,16),nn.Tanh(),nn.Linear(16,1))
    def forward(self,a,mode,override=None):
        batch=len(a)
        scores=self.gate(a.flatten(2)).squeeze(-1)
        if override is not None:
            chosen=override
        elif mode in ('R','L','P'):
            chosen=torch.tensor([0,2,5]).expand(batch,-1)
        elif mode=='H':
            chosen=torch.arange(6).expand(batch,-1)
        else:
            chosen=scores.topk(3,dim=1).indices.sort(1).values
        idx=(chosen[:,:,None]*7+torch.arange(7)).flatten(1)
        rows=torch.arange(batch)[:,None]
        f=a.flatten(1,2)
        if mode=='R':
            xy=f[rows,idx][:,:,-2:]
            idx=idx.gather(1,(xy[:,:,0]*100+xy[:,:,1]).argsort(dim=1))
        tokens=self.emb(f[rows,idx])
        if mode!='P':tokens=self.ssm(tokens)
        if mode in ('T','M') and self.training:
            # Hard selection, straight-through gate gradient on chosen tokens.
            prob=scores.softmax(1).gather(1,idx//7).unsqueeze(-1)
            tokens=tokens*(1+(prob-prob.detach())*6)
        # Undo the traversal, so the same classifier positions mean the same pixels.
        y=tokens.new_zeros(batch,42,12)
        y[rows,idx]=tokens
        return self.head(y),chosen
def fuse(p):
    e=-(p*p.clamp_min(1e-9).log()).sum(-1)/math.log(p.size(-1))
    weights=(-3*e).softmax(0)
    return (p*weights[:,:,None]).sum(0),weights

