"""Closed-loop illustration for Chapter 64B. This is not a learned robot policy."""
import os
for lib in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[lib] = "1"

from pathlib import Path
import argparse
import csv
import numpy as np

ROOT = Path(__file__).resolve().parent
DT, N, D = 0.025, 1024, 128
B = np.r_[704:748, 1022:1024]
R = np.arange(748, 768)
BOARD = np.r_[B, R]
ENDS = np.cumsum([0]+[48]*4+[16]*2+[44]*8+[16]*8)
ZONES = [np.arange(a, b) for a, b in zip(ENDS, ENDS[1:])]
PORT = [x[-8:-4] if i >= 14 else x[-(8 if i < 4 or 6 <= i < 14 else 4):]
        for i, x in enumerate(ZONES)]
INPUT = [np.arange(a, b) for a, b in [(768,864),(864,896),(896,928),
                                     (928,944),(944,976),(976,1008)]]
# Example fixed ordinary routes. Only the upstream port is visible to a recipient.
SOURCES = INPUT + [np.concatenate([PORT[j] for j in src]) for src in (
    (0,), (0,), (2,3), (1,4), (0,5), (1,2), (3,5), (4,5),
    (7,), (6,), (9,11), (9,), (10,), (10,), (8,), (11,12,13))]
STRIDE = np.array([2,4,1,1,8,8]+[1]*8+[4,2,4,8,8,2,1,4])
OWNER = np.repeat(np.arange(22), np.diff(ENDS))
OWNER = np.r_[OWNER, np.repeat(np.arange(22),2), np.full(20,22),
              np.full(254,23), np.full(2,24)]
CLOCK = np.arange(192)
SEED = 6402


def rms(x):
    return np.sqrt(np.mean(x*x, axis=-1))


def normalize(x):
    return x / np.sqrt((x*x).mean(axis=-1, keepdims=True)+1.e-6)


def matrix():
    """One address matrix with a hand-set operating point, no expert weights."""
    rng = np.random.default_rng(SEED)
    w = rng.normal(0, .18, (768, N))
    legal = []
    for i, rows in enumerate(ZONES):
        allowed = np.r_[rows, SOURCES[i], R]
        legal.append(allowed)
        w[np.ix_(rows, SOURCES[i])] += 2.
        w[np.ix_(rows, R)] += .6
        # Reserve a strong port path for speed and a second one for scanning.
        if i in (0,6,7,14,15):
            source = SOURCES[i]
            if i == 0:
                pref = np.where(np.arange(len(rows))%2, 1, 0)
                hot = source[pref*16+(np.arange(len(rows))//2)%16]
            else:
                hot = np.resize(source[int(i in (7,14))::2], len(rows))
            w[rows, hot] += 10.
        b = np.array([704+2*i,705+2*i])
        w[b, PORT[i][:2]] += 5.
    return w, legal


def encode(out, a, b, values, strength, basis):
    """Fixed channels with carrier variation. No trainable sensor front end."""
    u = np.resize(np.asarray(values, float), b-a)
    out[a:b] = np.asarray(strength)*(.16*basis[a:b]+u[:,None]*basis[0])


def run(block_spc=False, slide=True):
    rng = np.random.default_rng(SEED + 1)
    basis = rng.choice([-1.,1.], (N,D))
    w, legal = matrix()
    h = np.zeros((N,D))
    delta0 = h.copy()
    age = np.zeros(N)
    last = np.full(46, -1000)
    rid = np.full(20, -1)
    env, obs, snapshots = [], [], []
    prediction = .83
    v, x, cmd = .54, 0., .54
    # Simulated external operator response latency is 0.45 s.
    ask = -1
    decision = False
    pending, issued, published = False, -1, -1
    speed_window, scan_window = [], []
    for k in CLOCK:
        t = k*DT
        old = h.copy()
        m = np.zeros((N,N))
        active = np.zeros(N, bool)
        width = .83 - (.38*np.clip((t-.8)/.25,0.,1.) if slide else 0.)
        # Depth camera at 20 Hz, leg odometry and foot loads at 40 Hz.
        answer = ask >= 0 and k >= ask+18
        if k%2 == 0:
            depth = width+rng.normal(0,.006)
            err = depth-prediction
            prediction += .65*err
            risk = depth < .63
            distance = 1.60-x
            # Periodic head sweep makes opposite sides alternately more visible.
            yaw = 0. if not risk or answer else .48*np.sin(2*np.pi*(t-1.)/.45)
            left = .76+.09*np.sin(yaw)+rng.normal(0,.009)
            free = (answer and left > .63) or not risk
            signals = [1 if free else -1, .16 if free else 2.6*yaw,
                       8*err, depth, left, distance]
            for g, value in enumerate(signals):
                lo = 768+16*g
                encode(h, lo, lo+16, value, 1., basis)
            active[768:864] = True
        odom = max(0., v+rng.normal(0,.006))
        encode(h,896,928,1.,odom,basis)
        encode(h,928,944, [.52+.21*np.sin(4*np.pi*t+q*np.pi) for q in (0,1)], 1.,basis)
        active[896:944] = True
        if k%4 == 0:
            spoken = 1 if k < 12 or (answer and k-ask < 34) else 0
            encode(h,864,896,[.6,1.,-.8],spoken,basis)
            active[864:896] = True
        if k%8 == 0:
            encode(h,944,976,[1.,-.3],.55 if k < 32 or risk else .12,basis)
            encode(h,976,1008,[.63,.51],.8 if risk else .18,basis)
            active[944:1008] = True
        encode(h,1008,1022,[distance,cmd,answer],1.,basis)
        active[1008:1022] = True
        # Only the binder changes the two external report rows at the next tick.
        h[1022:] = 0
        if pending:
            encode(h,1022,1024,[1.,.74],1.,basis)
        active[1022:] = True
        z = normalize(h)
        new = h.copy()
        act = (k%STRIDE == 0)
        # The motion and focus decoders continue to see the previous version
        # of a port until the next synchronous commit.
        for i in np.flatnonzero(act):
            rows = ZONES[i]
            src = legal[i]
            src = src[(src < 748) | (src >= 768) | (age[src] < .5)]
            sub = w[np.ix_(rows, src)]
            logits = sub+2*(z[rows]@z[src].T)/D
            a = np.exp(logits-logits.max(axis=1,keepdims=True))
            g = a/a.sum(axis=1,keepdims=True)*np.tanh(sub)
            m[np.ix_(rows,src)] = g
            d = g@z[src]
            new[rows] = .5*h[rows]+.5*np.tanh(d+.25*np.roll(d,1,axis=1))
            active[rows] = True
            # End-of-local-step proposals; the core still sees B_k only.
            bb = np.array([704+2*i,705+2*i])
            ports = PORT[i][:2]
            new[bb] = np.tanh(w[bb,ports])[:,None]*new[ports]
            active[bb] = True
        # Each eligible piece of evidence bids for one of 20 public slots.
        # Match existing source identities first. Protect a slot until expiration.
        contrast = rms(delta0[B])
        merit = w[np.ix_(R,B)]+(z[R]@z[B].T)/D
        merit += 1.65*np.minimum(1.,contrast)[None,:]
        merit += .012*np.minimum(k-last,30)[None,:]
        valid = (rms(h[B]) > .035) & (age[B] <= .25) & (k-last >= 8)
        valid[-2:] = pending and not block_spc
        merit[:,~valid] = -np.inf
        for r0, owner0 in enumerate(rid):
            if owner0 >= 0:
                if age[R[r0]] < .50:
                    merit[r0,np.arange(46)!=owner0] = -np.inf
                else:
                    rid[r0] = -1
                    new[R[r0]] = 0.
        for r0, owner0 in enumerate(rid):
            if owner0 >= 0:
                merit[np.arange(20)!=r0,owner0] = -np.inf
        r,j = np.unravel_index(merit.argmax(), merit.shape)
        won = -1
        if np.isfinite(merit[r,j]) and merit[r,j] > 0:
            won = int(B[j])
            row = R[r]
            new[row] = h[won]
            m[row,won] = 1.
            rid[r], last[j], active[row] = j,k,True
            if j >= 44:
                pending, published = False, int(k)
        # The speech event requires an admitted report, not the observer alarm.
        if ask < 0 and published >= 0 and k > published and act[16]:
            ask = int(k)
        # Movement is read solely from the four motor decoder slots.
        if act[15]:
            score = (new[ZONES[15][-4:]]@basis[0]).mean()/D
            cmd = .54 if score > .12 else 0.
            if answer and cmd > 0:
                decision = True
        acc = np.clip((cmd-v)/DT,-1.8,1.2)
        x += DT*(v+.5*acc*DT)
        v = max(0., v+acc*DT)
        # Measure actual vector contributions, including the distinct B write.
        norm = rms(z)
        total = np.abs(m)*norm[None,:]
        total[R,:] = np.abs(m[R,:])*rms(h)[None,:]
        for i in np.flatnonzero(act):
            bb = np.array([704+2*i,705+2*i])
            total[bb,PORT[i][:2]] = rms(new[bb])
        inside = np.where(OWNER[:,None] == OWNER[None,:],total,0.)
        outside = total-inside
        mass = total[:704].sum(1)
        cancel = np.zeros(N)
        has = mass>1.e-10
        cancel[:704][has] = (1-rms(m[:704]@z)[has]/mass[has]).clip(0,1)
        age += DT
        age[active] = 0
        change = new-old
        frame = np.column_stack([rms(new),rms(change)/DT,outside.sum(1),
                                 outside.sum(0),inside.sum(1),cancel,rms(change-delta0),age])
        assert np.all(np.isfinite(frame)) and np.all(frame>=0.)
        assert np.isclose(frame[:,2].sum(),frame[:,3].sum())
        obs.append(frame)
        snapshots.append(new.copy())
        # SPC sees only the low-dimensional image. Gate on two sources with
        # physical anchors, outside the causal descendants of its own report.
        speed_window.append(frame[896:928,0].mean())
        scan_window.append(frame[784:800,1].mean())
        if (issued < 0 and len(speed_window)>=20 and
            max(speed_window[-12:]) < .045 and
            np.count_nonzero(np.array(scan_window[-20:]) > 12.) >= 4):
            issued, pending = int(k), True
        env.append([k,t,width,depth,left,yaw,odom,v,x,cmd,won,int(pending),
                    int(issued==k),int(published==k),int(ask==k),int(answer),int(decision)])
        h,delta0 = new,change
    return np.array(env),np.stack(obs),np.stack(snapshots)


FIELDS = 'tick time right_m depth_m left_m yaw_rad odom_mps speed_mps position_m command_mps winner waiting alarm admitted request answer left_route'.split()


def analyze():
    env, obs, state = run()
    blocked, base, _ = run(block_spc=True)
    stable, _, _ = run(slide=False)
    def first(column):
        return int(np.flatnonzero(env[:,column])[0])
    alarm, publish, ask, answer, left = map(first,[12,13,14,15,16])
    brake = int(np.flatnonzero((CLOCK>30)&(env[:,9]==0))[0])
    assert brake < alarm < publish < ask < answer <= left
    assert np.array_equal(obs[:publish],base[:publish])
    assert np.array_equal(blocked[:,12],env[:,12])
    assert np.array_equal(blocked[:ask+1,9],env[:ask+1,9])
    assert np.max(blocked[brake:,9]) == 0
    assert not blocked[:,13:].any() and not stable[:,12:].any()
    assert np.count_nonzero(env[:,13])==1 and np.count_nonzero(env[:,14])==1
    assert np.all(env[brake:left,9]==0)
    assert np.allclose(rms(state),obs[:,:,0])
    assert env[alarm,8] < 1.60
    chosen = [26,brake,alarm+1,publish,min(left+16,len(env)-1)]
    assert chosen == [26,44,68,69,112] and [alarm,ask,answer,left] == [67,72,90,96]
    assert env[68,10] == 715 and env[69,10] == 1022
    assert obs[68,1022,3] == 0 and obs[69,1022,3] > 0
    assert np.array_equal(state[69,750],state[69,1022])
    assert np.array_equal(state[68,756],state[67,715])
    assert np.count_nonzero(obs[69,R,2]) == 1
    assert np.isclose(obs[69,750,2],obs[69,1022,3])
    assert np.isclose(obs[69,1022,1],0.)
    assert np.array_equal(np.flatnonzero(obs[68,R,2]),[8])
    assert len(np.unique(BOARD)) == 66 and obs.shape == (192,N,8)
    # At an inactive expert, own state and submission are immutable. Its
    # output may still be read and contribute to another expert's changes.
    for i,rows in enumerate(ZONES):
        inactive = CLOCK%STRIDE[i] != 0
        owned = np.r_[rows,704+2*i,705+2*i]
        assert not obs[inactive][:,owned,1].any()
    print(dict(brake=brake,alarm=alarm,public=publish,request=ask,
               answer=answer,left=left,stop_x=round(float(env[alarm,8]),4)))
    print("Frames",chosen,"winning sources",env[chosen,10].astype(int).tolist())
    return env,obs,state,chosen


def save_trace(out,env):
    with out.open('w',encoding='utf-8',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(FIELDS)
        writer.writerows([[f'{x:.8g}' for x in row] for row in env])


def save_samples(out, obs, picks):
    """Long format, original units, before clipping or mapping to a color."""
    with out.open('w',encoding='utf-8',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['tick','board_row','physical_row','zone',*'ADIOXCPF'])
        for k in picks:
            for i,row in enumerate(BOARD):
                zone = ('input' if i < 12 else 'semantic' if i < 28 else
                        'output' if i < 44 else 'spc' if i < 46 else 'read')
                writer.writerow([k,i,row,zone,*[f'{x:.10g}' for x in obs[k,row]]])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dump',type=Path,help='Output folder for full precision arrays')
    args = parser.parse_args()
    data, x, states, picks = analyze()
    if args.dump:
        args.dump.mkdir(parents=True,exist_ok=True)
        save_trace(args.dump/'trace.csv',data)
        save_samples(args.dump/'selected_board.csv',x,picks)
        np.savez_compressed(args.dump/'state.npz',image=x,board=x[:,BOARD],
                            rows=BOARD,state=states,selected=picks)
