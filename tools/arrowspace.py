"""Preserve a visible gap even for oblique arrows into rounded boxes (SVG points)."""
import math, re, xml.etree.ElementTree as ET
def pairs(s):
    v=list(map(float,re.findall(r'-?\d+(?:\.\d+)?',s)))
    return [complex(x,y) for x,y in zip(v[::2],v[1::2])]
def pack(pts):
    return ' '.join(f'{p.real:.3f},{p.imag:.3f}' for p in pts)
def bounds(root):
    out={}
    for node in root.findall('.//{*}g[@class="node"]'):
        a=pairs(node.find('{*}path').get('d'))
        u=[z.real for z in a];v=[z.imag for z in a]
        out[node.find('{*}title').text]=(min(u),min(v),max(u),max(v))
    return out
def gap(box,p):
    l,b,r,t=box
    x,y=p.real,p.imag
    rad=min((t-b)/3,(r-l)/3,12)
    return math.hypot(max(l+rad-x,x-r+rad,0),max(b+rad-y,y-t+rad,0))-rad
def left(curve,u):
    a,b,c,d=curve
    e=a+(b-a)*u; f=b+(c-b)*u; g=c+(d-c)*u
    h=e+(f-e)*u; i=f+(g-f)*u
    return [a,e,h,h+(i-h)*u]
def space(svg):
    boxes=bounds(ET.fromstring(svg))
    def clean(m):
        group=re.sub(r'<polyline [^>]+/>','',m[0])
        edge=ET.fromstring(group)
        box=boxes[edge.find('title').text.split('->')[-1]]
        arrow=edge.find('polygon').get('points')
        poly=pairs(arrow)
        group=group.replace('<polygon ','<polygon stroke-linejoin="round" ')
        if min(gap(box,z) for z in poly)>=2.85:return group
        path=edge.find('path').get('d')
        curve=pairs(path)
        # Trim the final cubic using de Casteljau subdivision, then translate
        # the original head. The page size and node anchors remain unchanged.
        for i in range(1,101):
            tail=left(curve[-4:],1-i/100)
            shifted=[z+(tail[-1]-curve[-1]) for z in poly]
            if min(gap(box,z) for z in shifted)>=2.85:break
        else:raise ValueError(edge.find('title').text)
        data='M'+pack(curve[:1])+'C'+pack(curve[1:-3]+tail[1:])
        return group.replace(arrow,pack(shifted)).replace(path,data)
    return re.sub(r'<g [^>]*class="edge"[^>]*>.*?</g>',clean,svg,flags=re.S)
