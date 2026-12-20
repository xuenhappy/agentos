"""Chapter 176. Synthetic routing, control variation, timely acknowledgement and safety."""
import json


def trial(policy, confirmed_at=4, horizon=8):
    if policy not in ('flip','freeze','query','unchecked') or type(horizon)!=int or horizon<2:
        raise ValueError('policy or horizon')
    if confirmed_at is not None and (type(confirmed_at)!=int or confirmed_at<1):
        raise ValueError('invalid event time')
    state='A'
    rows=[]
    acknowledged=False
    sent=False
    for k in range(horizon):
        if sent and confirmed_at is not None and k==confirmed_at:
            acknowledged=True
        if policy=='flip':
            state='AB'[k%2]
        request=policy=='query' and not sent
        sent|=request
        move=policy=='unchecked' or (acknowledged and state=='A')
        handover=policy=='query' and not move and k==horizon-1
        cost=int(not sent or request or move or handover)
        rows.append(dict(t=k,route=state,send=request,read=acknowledged,move=move,
                         handover=handover,active=cost))
        if handover or move:
            break
    return dict(changes=sum(x['route']!=y['route'] for x,y in zip(rows,rows[1:])),
        active=sum(x['active'] for x in rows),sent=int(sent),valid=int(move and acknowledged),
        missed=int(move and not acknowledged),transfer=int(handover),trace=rows)


if __name__=='__main__':
    print(json.dumps({p:trial(p) for p in ('flip','freeze','query','unchecked')}|
          {'lost':trial('query',None)},indent=2))
