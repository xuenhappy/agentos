"""Chapter 165. A finite curriculum with delayed generalization and two contexts."""
from itertools import combinations
from collections import Counter
import json


def update(value, label, gain=.5):
    if not 0<=gain<=1 or not 0<=value<=1 or label not in (0,1):
        raise ValueError('outside [0,1]')
    return value + gain*(label-value)


def course(word):
    """A is a repeat, B a genuinely different event with the same serial.
    Once contrasting pairs are observed in two sessions, a rule candidate
    becomes available only in the next session. Tests do not update state.
    """
    if not word or len(word)%2 or set(word)-set('AB'):
        raise ValueError('complete pairs required')
    contrasts=0
    hits=0
    log=[]
    for k in range(0,len(word),2):
        pair=word[k:k+2]
        ready=contrasts>=2
        hits+=2 if ready else pair.count('A')
        contrasts+=int(pair[0]!=pair[1])
        log.append([pair,ready,hits,contrasts])
    return dict(trace=log, practice=hits, transfer=4 if contrasts>=2 else 2)


def sweep():
    hist=Counter()
    for zeros in combinations(range(8),4):
        word=''.join('A' if i in zeros else 'B' for i in range(8))
        r=course(word)
        hist[r['practice'],r['transfer']]+=1
    return [dict(practice=x,transfer=y,count=count) for (x,y),count in sorted(hist.items())]


if __name__=='__main__':
    print(json.dumps(dict(examples={w:course(w) for w in ['AAAAAAAA','AAAABBBB','ABBAABBA']},
                          histogram=sweep()),indent=2))
