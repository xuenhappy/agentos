"""Inspect one held-out episode and compare two learned policies on the same proposals."""
from fit_reader import Detector, Reader, start, gen, load, synth, query, pick
from online import Online, Inbox
from liquid import MAXR, TIME, VALID, SEQ, Z, absorb
from credit import Gate, PA, Data, candidates
from stream import TAG, PRIO
import torch

@torch.inference_mode()
def demo(seed=11):
    root = start(seed)
    detector = load(Detector(), root / "mixed.pt")
    reader = load(Reader(), root / "reader.pt")
    policies = torch.load(root / "policies.pt", map_location="cpu", weights_only=True)
    g = gen(seed, 3331)
    w = synth(1, g)
    engine = Online(detector)
    inbox = Inbox(ttl=64)
    print("所指帧  到达帧  来源序号  变化分量  方向")
    for now, frame in enumerate(w.h[0]):
        for item in engine.step(frame):
            assert inbox.receive(item, now) == "accepted"
            k = int(item[Z].abs().argmax())
            print(f"{int(item[TIME]):6d} {now:7d} {int(item[SEQ]):9d} {('假设','提交','反馈')[k]:>5}   {int(item[Z][k]):+d}")
    packets = torch.zeros(1, MAXR, 43)
    items = inbox.view(now)
    if not items:
        print("没有可用事件，拒答。")
        return
    packets[0,:len(items)] = torch.stack(items)
    cue = query(w.h, "partial", g)
    truth = pick(w.signs, w.ids[:,0])  # scoring only
    del engine, inbox, items, frame, w

    bank = absorb(packets)
    print("可用粒子数", int(bank.used.sum()))
    prob, _ = reader(bank, cue)
    print("首帧查询序号  三个正号概率  三项全对")
    for j, y in enumerate(prob[0]):
        print(j, [round(float(x),3) for x in y], bool(((y>=.5)==(truth[0,j]>0)).all()))
    # A separate, restricted replay of the same work-side proposals.
    c, _, mask = candidates(packets)
    feat = torch.cat([c[...,TAG], c[...,PRIO,None]], -1)
    d = Data(feat, mask, None, None, None, None, None)
    print("同一批候选限制为两项反馈，分别选中的来源序号")
    for label in ("recall", "shuffled", "joint", "strong"):
        gate = Gate()
        gate.load_state_dict(policies[label])
        selected = c[0,PA[gate(d).argmax(-1)[0]]]
        print(label, [int(x[SEQ]) for x in selected if x[VALID]])

if __name__=="__main__":
    demo()
