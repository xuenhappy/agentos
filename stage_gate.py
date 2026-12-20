"""Chapter 166. A local lifecycle decision under missing evidence and hard vetoes."""
from collections import deque
import json


class Gate:
    def __init__(self):
        self.record=deque(maxlen=3)
        self.opened=False
        self.consecutive=0

    def step(self, value, veto=False):
        if type(veto) != bool or (value is not None and
                (type(value) != int or not 0<=value<=100)):
            raise ValueError('integer percentage or None')
        if veto or value is None:
            self.record.clear()
            self.opened=False
            self.consecutive=0
            return ('blocked' if veto else 'unknown',None,0,False)
        self.record.append(value)
        if len(self.record)<3:
            return ('collect',None,0,False)
        points=sum(self.record)
        if self.opened:
            if points<180:
                self.opened=False
                self.consecutive=0
        else:
            self.consecutive=self.consecutive+1 if points>240 else 0
            if self.consecutive>=2:
                self.opened=True
                self.consecutive=0
        return ('ready' if self.opened else 'hold',points,self.consecutive,self.opened)


def replay():
    g=Gate()
    result=[]
    for t,x in enumerate([84,84,72,90,84,66,50,64,60,95,95,95,95,95,None,90],1):
        result.append([t,x,*g.step(x,t==14)])
    return result


if __name__=='__main__':
    print(json.dumps(replay()))
