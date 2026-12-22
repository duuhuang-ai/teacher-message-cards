"""Verify native approved-style text and rendered field bounds; not an art/style judge."""
from pathlib import Path
from collections import Counter
from zipfile import ZipFile
from lxml import etree as E
import argparse,hashlib,json,re
from build_approved_cards import PACKS

NS={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','v':'urn:schemas-microsoft-com:vml',
    'h':'http://www.w3.org/1999/xhtml'}
def norm(s):return re.sub(r'\s+','',s)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def verify(manifest,docx,bbox):
    assert manifest['schema_version']=='approved-style-1'
    assert sha(docx)==manifest['word_sha256'],'DOCX differs from manifest.'
    config=PACKS/manifest['style_id']/'style.json'
    assert sha(config)==manifest['style_config_sha256'],'Style config differs from the build.'
    style=json.loads(config.read_text());baseline={(f['kind'],f['position']):f for f in style['fields']}
    with ZipFile(docx) as z:
        root=E.fromstring(z.read('word/document.xml'))
        shapes={s.get('id'):s for s in root.xpath('//v:rect[v:textbox]',namespaces=NS)}
        images=[hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if n.startswith('word/media/')]
    assert manifest['background_sha256'] in images,'Background mismatch.'
    assert not root.xpath('//w:tbl',namespaces=NS),'Table grid retained.'
    assert len(shapes)==sum(map(len,manifest['fields'])),'Native field count differs.'
    pages=E.parse(str(bbox)).findall('.//h:page',NS)
    assert len(pages)==len(manifest['pages']),'PDF page count differs.'
    line_counts=[]
    for pi,(page,fields) in enumerate(zip(pages,manifest['fields'])):
        assert abs(float(page.get('width'))-595.276)<1 and abs(float(page.get('height'))-841.89)<1,'Not A4 portrait.'
        words=[(''.join(n.itertext()),*(float(n.get(k)) for k in ['xMin','yMin','xMax','yMax'])) for n in page.findall('.//h:word',NS)]
        consumed=Counter();body_counts=[]
        for f in fields:
            source=baseline[(f['kind'],f['position'])]
            for key in ['band_pt','align','line_pt']:assert f[key]==source[key],'Approved geometry or typography changed.'
            for part,ref in zip(f['runs'],source['runs']):
                for key in ['font','size','color','bold']:assert part[key]==ref[key],'Approved font changed.'
            sh=shapes[f['id']];assert sh.get('filled')==sh.get('stroked')=='f'
            assert 'mso-wrap-style:square' in sh.get('style'),'No internal word wrapping.'
            native=''.join(sh.xpath('.//w:t/text()',namespaces=NS))
            expected=''.join(p['text'] for p in f['runs'])
            assert norm(native)==norm(expected),f'{f["id"]}: native text mismatch.'
            b=f['band_pt'];selected=[]
            for wi,(text,x0,y0,x1,y1) in enumerate(words):
                cx,cy=(x0+x1)/2,(y0+y1)/2
                if b['x']-1<=cx<=b['x']+b['w']+1 and b['y']-1<=cy<=b['y']+b['h']+1:
                    selected.append((text,x0,y0,x1,y1));consumed[wi]+=1
            assert norm(''.join(v[0] for v in selected))==norm(expected),f'{f["id"]}: rendered text missing, clipped, or in another field.'
            for text,x0,y0,x1,y1 in selected:
                assert b['x']-2<=x0 and x1<=b['x']+b['w']+2,f'{f["id"]}: horizontal overflow.'
                assert b['y']-2<=y0 and y1<=b['y']+b['h']+2,f'{f["id"]}: vertical overflow.'
            if f['kind']=='body':body_counts.append(len({round(v[2],1) for v in selected}))
        assert len(consumed)==len(words) and all(n==1 for n in consumed.values()),f'Page {pi+1}: unexpected or overlapping text.'
        line_counts.append(body_counts)
    return dict(passed=True,pages=len(pages),cards=manifest['total'],native_fields=len(shapes),body_lines=line_counts,
                fixed_style_geometry=True,background_matches=True,visual_style='requires_manual_review',editorial='requires_manual_review')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for a in ['manifest','docx','bbox']:p.add_argument('--'+a,type=Path,required=True)
    a=p.parse_args();print(json.dumps(verify(json.loads(a.manifest.read_text()),a.docx,a.bbox),ensure_ascii=False,indent=2))
if __name__=='__main__':main()
