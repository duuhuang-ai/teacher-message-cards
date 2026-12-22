"""Build native editable cards using the actual approved per-position typography."""
from pathlib import Path
import argparse, copy, hashlib, json, math
from lxml import etree as E
from docx import Document
from docx.shared import Cm, Pt
from docx.enum.section import WD_SECTION_START
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from build_cards import load_records, validate_copy, font, tiny

PACKS = Path(__file__).resolve().parents[1] / 'assets/approved-styles'
V = 'urn:schemas-microsoft-com:vml'
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
W10 = 'urn:schemas-microsoft-com:office:word'

def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def put_image(paragraph, image, x, y, width, height):
    inline = paragraph.add_run().add_picture(str(image), width=Cm(width), height=Cm(height))._inline
    anchor = OxmlElement('wp:anchor')
    for k,v in dict(distT='0',distB='0',distL='0',distR='0',simplePos='0',relativeHeight='0',
                    behindDoc='1',locked='1',layoutInCell='0',allowOverlap='1').items(): anchor.set(k,v)
    simple=OxmlElement('wp:simplePos');simple.set('x','0');simple.set('y','0');anchor.append(simple)
    for axis,value in [('H',x),('V',y)]:
        pos=OxmlElement('wp:position'+axis);pos.set('relativeFrom','page')
        off=OxmlElement('wp:posOffset');off.text=str(int(Cm(value)));pos.append(off);anchor.append(pos)
    for tag in ['wp:extent','wp:effectExtent']:
        child=inline.find(qn(tag))
        if child is not None: anchor.append(child)
    anchor.append(OxmlElement('wp:wrapNone'))
    for tag in ['wp:docPr','wp:cNvGraphicFramePr','a:graphic']:
        child=inline.find(qn(tag))
        if child is not None: anchor.append(child)
    inline.getparent().replace(inline,anchor)

def put_field(anchor, field, ident):
    band=field['band_pt'];run=OxmlElement('w:r');pict=OxmlElement('w:pict')
    shape=E.Element('{%s}rect'%V,nsmap={'v':V,'w':W,'w10':W10})
    shape.set('id',ident);shape.set('filled','f');shape.set('stroked','f')
    shape.set('style',f'position:absolute;margin-left:{band["x"]:.4f}pt;margin-top:{band["y"]:.4f}pt;width:{band["w"]:.4f}pt;height:{band["h"]:.4f}pt;z-index:10;mso-position-horizontal-relative:page;mso-position-vertical-relative:page;mso-wrap-style:square')
    box=E.SubElement(shape,'{%s}textbox'%V);box.set('inset','0,0,0,0')
    content=OxmlElement('w:txbxContent');p=OxmlElement('w:p');para=Paragraph(p,None)
    fmt=para.paragraph_format;fmt.space_before=fmt.space_after=Pt(0);fmt.line_spacing=Pt(field['line_pt'])
    fmt.left_indent=fmt.right_indent=fmt.first_line_indent=Cm(0)
    fmt.keep_with_next=False;fmt.widow_control=False
    fmt.alignment={'center':WD_ALIGN_PARAGRAPH.CENTER,'left':WD_ALIGN_PARAGRAPH.LEFT,
                   'right':WD_ALIGN_PARAGRAPH.RIGHT,'both':WD_ALIGN_PARAGRAPH.JUSTIFY}[field['align']]
    grid=OxmlElement('w:snapToGrid');grid.set(qn('w:val'),'0');p.get_or_add_pPr().append(grid)
    for part in field['runs']:
        font(para.add_run(part['text']),part['size'],part['color'],part['bold'],family=part['font'])
    content.append(p);box.append(content)
    wrap=E.SubElement(shape,'{%s}wrap'%W10);wrap.set('type','none');wrap.set('anchorx','page');wrap.set('anchory','page')
    pict.append(shape);run.append(pict);anchor.append(run)

def build(style_id, input_path, output, background=None, previous_inputs=(), reuse_copy=False):
    if Path(style_id).name!=style_id: raise ValueError('Use a bundled style id.')
    folder=PACKS/style_id;config_path=folder/'style.json';style=json.loads(config_path.read_text())
    original_art=folder/style['background']
    if digest(original_art)!=style['provenance']['background_sha256']: raise ValueError('Bundled approved background changed.')
    checked=load_records(input_path,None);validate_copy(checked,previous_inputs,reuse_copy)
    records=json.loads(input_path.read_text())
    if style['background_mode']=='page' and len(records)%8: raise ValueError('This page-art style requires a multiple of 8; do not print empty cards.')
    required={p['binding'] for f in style['fields'] for p in f['runs'] if 'binding' in p}
    for i,row in enumerate(records,1):
        for key in required:
            value=row.get(key)
            if not isinstance(value,str) or not value.strip() or '\n' in value or '\r' in value: raise ValueError(f'Card {i}: {key} required as one line.')
        if 'motto' in required and not 5<=len(row['motto'])<=18: raise ValueError(f'Card {i}: motto must be 5–18 characters.')
    if len({r['card_title'] for r in records})!=len(records): raise ValueError('Repeat card title; review the topics.')
    output=output.resolve();manifest_path=output.with_suffix('.manifest.json')
    if output.exists() or manifest_path.exists(): raise FileExistsError('Refusing to overwrite existing outputs.')
    art=background.resolve() if background else original_art
    if not art.is_file(): raise FileNotFoundError(art)
    doc=Document();doc.styles['Normal'].font.name='Songti SC';doc.styles['Normal'].font.size=Pt(10)
    doc.core_properties.title='期末评语卡 '+style['name'];doc.core_properties.author=''
    pages=[records[i:i+8] for i in range(0,len(records),8)];rendered_fields=[]
    g=style['page']
    for page_index,items in enumerate(pages):
        sec=doc.sections[0] if not page_index else doc.add_section(WD_SECTION_START.NEW_PAGE)
        if page_index:
            tiny(doc.paragraphs[-1]);sec.header.is_linked_to_previous=False;sec.footer.is_linked_to_previous=False
        sec.page_width=Cm(21);sec.page_height=Cm(29.7)
        sec.left_margin=sec.right_margin=Cm(g['left_cm']);sec.top_margin=Cm(g['top_cm']);sec.bottom_margin=Cm(.8)
        sec.header_distance=sec.footer_distance=Cm(.15)
        head=sec.header.paragraphs[0];tiny(head);tiny(sec.footer.paragraphs[0])
        if style['background_mode']=='page': put_image(head,art,0,0,21,29.7)
        else:
            for i in range(len(items)):
                put_image(head,art,g['left_cm']+i%2*(g['card_w_cm']+g['gap_cm']),
                          g['top_cm']+i//2*(g['card_h_cm']+g['gap_cm']),g['card_w_cm'],g['card_h_cm'])
        para=doc.add_paragraph();tiny(para);fields=[]
        for source in style['fields']:
            pos=source['position']
            if pos is not None and pos>=len(items):continue
            field=copy.deepcopy(source)
            for part in field['runs']:
                if 'binding' in part: part['text']=items[pos][part['binding']]
            ident=f'{field["kind"]}_{page_index}_{pos if pos is not None else "page"}'
            put_field(para._p,field,ident);field['id']=ident;fields.append(field)
        rendered_fields.append(fields)
    output.parent.mkdir(parents=True,exist_ok=True);doc.save(output)
    manifest=dict(schema_version='approved-style-1',style_id=style_id,style_config_sha256=digest(config_path),
                  background_sha256=digest(art),background_mode=style['background_mode'],total=len(records),
                  pages=pages,fields=rendered_fields,geometry=g,word_sha256=digest(output))
    manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    return dict(docx=str(output),manifest=str(manifest_path),cards=len(records),pages=len(pages),style=style_id)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--style',required=True);p.add_argument('--input',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--background',type=Path)
    p.add_argument('--previous-input',type=Path,action='append',default=[])
    p.add_argument('--reuse-copy',action='store_true',help='Only authorized reuse, current-draft revision or internal regression.')
    args=p.parse_args()
    try: print(json.dumps(build(args.style,args.input,args.output,args.background,args.previous_input,args.reuse_copy),ensure_ascii=False))
    except (ValueError,OSError,KeyError) as e:p.error(str(e))

if __name__=='__main__':main()
