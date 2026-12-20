"""Optional release audit with PyMuPDF. Match each internal destination to the printed crosswalk."""
from collections import Counter
from pathlib import Path as P
import fitz,re,json,sys
from part_index import records,display
def audit(file):
    doc=fitz.open(file)
    toc=doc.get_toc()
    assert all(1<=r[-1]<=len(doc) for r in toc)
    entry=next((r for r in toc if r[1]=='原稿与新版专题索引'),None)
    consolidated=P(file).stem=='AgentOS'
    if consolidated:
        assert entry and len(doc)>=2522
        assert len([r for r in toc if r[2]>=entry[2] and r[0]==entry[0]+1])==142
    targets={}
    stem='main' if consolidated else P(file).stem
    if stem in ('main','first','epistemology','part2','part3','part4'):
        starts,_=records(stem)
        named=[(m[1],p) for _,name,p in toc if (m:=re.match(r'第\s*(\d+[A-Z]?)\s*章',name))]
        assert [x[0] for x in named]==[display(k) for k in starts],(file,len(named),len(starts))
        # Numbered sections remain valid hyperlink destinations, but no longer bookmarks.
        assert not any(re.match(r'^\d+[A-Z]?\.\d+',name) for _,name,_ in toc)
        offsets={p-folio for (_,p),folio in zip(named,starts.values())}
        assert len(offsets)==1,(file,offsets)
        offset=offsets.pop()
        if consolidated:
            aux=P('build/main.aux').read_text()
            anchors=re.findall(r'\\newlabel\{long:[^}]+\}\{\{(\d+\.\d+\.\d+)\}\{(\d+)\}',aux)
            targets={number:int(pg)+offset-1 for number,pg in anchors}
            assert len(anchors)==len(targets)==2386
            assert all(0<=ix<len(doc) for ix in targets.values())
            if doc.get_page_labels():
                assert all(doc[ix].get_label()==str(ix-offset+1) for ix in set(targets.values()))
    counters=Counter()
    destinations=set()
    misplaced=set()
    original=Counter()
    for i,p in enumerate(doc):
        t=p.get_text(clip=fitz.Rect(0,60,595,785))
        assert t.strip() and '\ufffd' not in t,(file,i+1)
        for link in p.get_links():
            if link['kind']==fitz.LINK_URI:
                counters['external']+=1
                if entry and i>=entry[2]-1:
                    original[link['uri']]+=1
                continue
            assert 'page' in link and 0<=link['page']<len(doc),(i+1,link)
            counters['internal']+=1
            if consolidated and i>=entry[2]-1:
                dest=link.get('nameddest','').removeprefix('subsection.')
                if targets[dest]!=link['page']:
                    misplaced.add((dest,link['page']+1,targets[dest]+1))
                destinations.add(dest)
                counters['index_links']+=1
    if consolidated:
        assert not misplaced,("section, actual PDF page, expected PDF page", sorted(misplaced))
        assert len(destinations)==2386
        source=P('notes/review.tsv').read_text().splitlines()[1:]
        assert len(source)==2460
        assert original==Counter(r.split('\t')[10] for r in source)
    result=dict(name=P(file).stem,pages=len(doc),bookmarks=len(toc),**counters)
    if consolidated:
        result.update(sources=len(original),destinations=len(destinations),index_pages=len(doc)-entry[2])
    print(json.dumps(result,ensure_ascii=False),flush=True)
    return result
if __name__=='__main__':
    for doc in sys.argv[1:] or ['build/'+n+'.pdf' for n in ('AgentOS','first','epistemology','part2','part3','part4')]:
        audit(doc)
