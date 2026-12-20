"""A deterministic table of counterfactual outcomes, NOT a physics model."""
import itertools,json
from kernel import consolidate,Observation
from statistics import mean
def evidence(partition):
    # Only the old site, two independent partitions, two material states.
    return [Observation(f'{partition}/{state}/{j}',state,int(state=='wet'))
        for state in ('wet','dry') for j in range(4)]

def run():
    model=consolidate(evidence('fit'),evidence('holdout'))
    # Body B has the reverse conditional response. The policy can only see
    # the body version, not the new response table before calibration.
    results={}
    for body in ('A','B'):
        rows=[]
        for scene,wet in itertools.product(('old','new'),(False,True)):
            state='wet' if wet else 'dry'
            risk=wet if body=='A' else not wet
            policies={
                'never':False,'place':scene=='old','always':True,
                'relation':model[state][0]>.5,
                'versioned':model[state][0]>.5 if body=='A' else True}
            for name,probe in policies.items():
                miss=risk and not probe
                rows.append(dict(site=scene,body=body,wet=wet,policy=name,
                                 probe=probe,miss=miss,cost=int(probe)+4*int(miss)))
        results[body]={'rows':rows,'means':{name:mean(r['cost'] for r in rows if r['policy']==name)
                                           for name in policies}}
    return results
if __name__=='__main__':print(json.dumps(run(),indent=2))
