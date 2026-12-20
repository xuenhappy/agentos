"""Optional PyTorch path for Chapters 128-129. Journal identity stays on the host."""
import torch
from torch import nn
from torch.nn import functional as F
from torch.nn.utils.rnn import pack_padded_sequence


def checked_direction(x):
    lengths = torch.linalg.vector_norm(x, dim=-1)
    if not (torch.isfinite(lengths) & (lengths > 1.e-8)).all().item():
        raise ValueError("invalid direction")
    return F.normalize(x, dim=-1)


class TrajectoryEncoder(nn.Module):
    def __init__(self, h_dim, e_dim):
        super().__init__()
        self.gru = nn.GRU(h_dim, e_dim, batch_first=True)
        self.proj = nn.Linear(e_dim + 2*h_dim, e_dim)

    def forward(self, x, lengths):
        if (x.ndim != 3 or x.size(0) == 0 or lengths.dtype != torch.long or
                lengths.shape != (x.size(0),) or
                ((lengths < 1) | (lengths > x.size(1))).any().item()):
            raise ValueError("invalid trajectory lengths")
        packed = pack_padded_sequence(x, lengths.cpu(), batch_first=True,
                                      enforce_sorted=False)
        _, hidden = self.gru(packed)
        last = x[torch.arange(len(x),device=x.device), lengths.to(x.device)-1]
        return checked_direction(self.proj(torch.cat((hidden[-1],x[:,0],last),-1)))


class ParticleStore(nn.Module):
    """Fixed-capacity single-subject view, one encoder, one writer, no slot recycling."""
    def __init__(self, cap, e_dim, h_dim):
        super().__init__()
        for key,dim in (("z",e_dim),("start",h_dim),("end",h_dim)):
            self.register_buffer(key,torch.zeros(cap,dim))
        for key in ("mass","confidence","importance","novelty","error","consolidation"):
            self.register_buffer(key,torch.zeros(cap))
        self.register_buffer("event",torch.zeros(cap,dtype=torch.long))
        self.register_buffer("valid",torch.zeros(cap,dtype=torch.bool))

    @torch.no_grad()
    def write(self, eid, z, start, end, mass=1., confidence=1., importance=0.,
              novelty=0., error=0., consolidation=0.):
        if type(eid) is not int or eid <= 0 or ((self.event == eid) & self.valid).any().item():
            raise ValueError("duplicate or invalid event")
        free = (~self.valid).nonzero().flatten()
        if not free.numel():
            raise BufferError("no free slot")
        i = free[0].item()
        fields = dict(z=z,start=start,end=end,mass=mass,confidence=confidence,
                      importance=importance,novelty=novelty,error=error,
                      consolidation=consolidation)
        for name,x in fields.items():
            dest = getattr(self,name)[i]
            v = torch.as_tensor(x,device=dest.device,dtype=dest.dtype).detach()
            if (dest.shape != v.shape or not v.isfinite().all().item() or
                    (dest.ndim == 0 and v.item()<0)):
                raise ValueError(name)
            dest.copy_(checked_direction(v) if name=="z" else v)
        self.event[i] = eid
        self.valid[i] = True
        return i

    @torch.no_grad()
    def recall(self, q, k):
        if type(k) is not int or k < 0 or q.shape != self.z.shape[1:]:
            raise ValueError("bad query")
        live = self.valid.nonzero().flatten()
        scores = self.z[live] @ checked_direction(q.to(self.z))
        order = torch.argsort(self.event[live],stable=True)
        chosen = order[torch.argsort(scores[order],descending=True,stable=True)[:k]]
        return self.event[live[chosen]].clone(), scores[chosen]

    @torch.no_grad()
    def tick(self, dt, base, hits=(), bonus=0., alpha=0.):
        coeffs = self.mass.new_tensor([dt,base,bonus,alpha])
        if not (coeffs.isfinite() & (coeffs >= 0)).all().item():
            raise ValueError("invalid step")
        rates = base/(1+self.importance)/(1+self.confidence) + alpha*torch.exp(-self.error)
        out = self.mass*torch.exp(-dt*rates)
        idx = torch.as_tensor(hits,device=out.device,dtype=torch.long)
        if idx.ndim!=1 or ((idx<0) | (idx>=len(out))).any().item() or not self.valid[idx].all().item():
            raise ValueError("invalid slots")
        out.index_add_(0,idx,torch.full_like(out[idx],bonus))
        if not out[self.valid].isfinite().all().item():
            raise ValueError("invalid mass")
        self.mass[self.valid] = out[self.valid]

    @torch.no_grad()
    def macro(self, slots):
        idx = torch.as_tensor(slots,device=self.z.device,dtype=torch.long)
        if (idx.ndim != 1 or idx.numel()!=idx.unique().numel() or
                ((idx<0) | (idx>=len(self.z))).any().item() or not self.valid[idx].all().item()):
            raise ValueError("invalid members")
        w = self.mass[idx]
        total = w.sum()
        if not total.isfinite().item() or total.item()<=0:
            raise ValueError("empty group")
        return total,checked_direction((w/total) @ self.z[idx])

    @torch.no_grad()
    def sample(self, size, floor=.1, generator=None):
        w = (self.mass*self.confidence*(self.error+floor)).masked_fill(~self.valid,0)
        total = w.sum()
        if not (floor>0 and total.isfinite().item() and size>0):
            raise ValueError("invalid distribution")
        if total.item()==0:
            return self.event[:0]
        return torch.multinomial(w/total,size,replacement=True,generator=generator)


class StructuralMemory(nn.Module):
    def __init__(self, h_dim, action_dim, width):
        super().__init__()
        self.model = nn.Sequential(nn.Linear(h_dim+action_dim,width),nn.SiLU(),
                                   nn.Linear(width,width),nn.SiLU(),nn.Linear(width,h_dim))

    def forward(self,h,a):
        return self.model(torch.cat((h,a),dim=-1))


def train_step(candidate, optimizer, h, action, observed):
    """Train a private candidate. No publication or historical state changes."""
    optimizer.zero_grad(set_to_none=True)
    pred = candidate(h.detach(),action.detach())
    if pred.shape != observed.shape or not pred.numel():
        raise ValueError("invalid batch")
    loss = F.mse_loss(pred,observed.detach())
    if not loss.isfinite().item():
        raise ValueError("nonfinite loss")
    loss.backward()
    if any(p.grad is None or not p.grad.isfinite().all().item() for p in candidate.parameters()):
        optimizer.zero_grad(set_to_none=True)
        raise ValueError("invalid gradient")
    optimizer.step()
    return loss.item()
