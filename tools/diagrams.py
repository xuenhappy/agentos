"""Compile each named relationship exactly once. Requires Graphviz with Pango and Inkscape 1.x."""
import re,json,subprocess,pathlib as p,concurrent.futures as cf
from arrowspace import space
out=p.Path('build');out.mkdir(exist_ok=True)
graphs=json.loads(p.Path('notes/graphs.json').read_text())
def render(pair):
    name,relations=pair
    path=out/(name+'.pdf')
    q=lambda s:json.dumps(s,ensure_ascii=False)
    arcs=list(dict.fromkeys((u,v) for chain in relations.split(';') for parts in [chain.split('>')] for u,v in zip(parts,parts[1:])))
    assert arcs and all(u and v for u,v in arcs)
    nodes=list(dict.fromkeys(node for pair in arcs for node in pair))
    mode='TB' if len(nodes)>5 and len(arcs)>5 and len(relations.split(';'))>=3 else 'LR'
    body=['digraph G {',f'graph[rankdir={mode} bgcolor="transparent" pad=0.06 nodesep=0.17 ranksep=0.285 margin=0]',
          'node[shape=box width=0 height=0 style="filled,rounded" margin="0.075,0.028" fontsize=12 fontname="Noto Sans CJK SC" color="#98B7B2" fillcolor="#EFF6F4" fontcolor="#163B39"]',
          'edge[arrowhead=nonenormal arrowsize=0.61 color="#407B75" penwidth=1.1]']
    for i,n in enumerate(nodes):
        attr='fillcolor="#155956" fontcolor="white" color="#155956"' if not i else ('fillcolor="#FFF1D9" color="#C18B40" fontcolor="#633B14"' if n not in {u for u,v in arcs} else '')
        body.append(f'{q(n)} [{attr}]')
    for u,v in arcs:
        back=' [color="#B37528" style=dashed]' if nodes.index(v)<nodes.index(u) and v==nodes[0] else ''
        body.append(q(u)+' -> '+q(v)+back)
    source='\n'.join(body+['}'])
    dot=out/(name+'.dot')
    svg=dot.with_suffix('.svg')
    if not path.exists() or path.stat().st_mtime<max(p.Path(__file__).stat().st_mtime,p.Path("tools/arrowspace.py").stat().st_mtime) or not dot.exists() or dot.read_text()!=source or not path.exists() or not svg.exists():
        dot.write_text(source)
        # Reserve half an arrow length at the destination. Graphviz fills this
        # interval with a short line. Keep the arrow polygon but omit that line.
        v=subprocess.check_output(['dot','-Tsvg',str(dot)],text=True)
        v=space(v)
        assert v.count('class="edge"')==len(arcs)
        svg.write_text(v)
        subprocess.run(['inkscape',str(svg),'--export-type=pdf','--export-filename='+str(path.with_suffix(".tmp.pdf"))],check=True,stderr=subprocess.PIPE)
        path.with_suffix(".tmp.pdf").replace(path)
with cf.ThreadPoolExecutor(5) as pool:list(pool.map(render,graphs.items()))
print(len(graphs),'diagrams')
