"""Build editable A4 teacher-message cards from portable inputs and backgrounds."""
from pathlib import Path
import argparse
import json
import math
import re

from docx import Document
from borderless_layout import apply_textboxes
from docx.shared import Cm, Pt, RGBColor
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ROW_HEIGHT_RULE, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION_START
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

SKILL = Path(__file__).resolve().parents[1]
W, H, GX, GY = 9.2, 9.2 / 1.5, .4, .4
LEFT = (21 - 2 * W - GX) / 2
TOP = (29.7 - 4 * H - 3 * GY) / 2
TOP_MARGIN = TOP
SIGNATURE = '爱你的老师 ________'


def element(tag, **attrs):
    item = OxmlElement('w:' + tag)
    for key, value in attrs.items():
        item.set(qn('w:' + key), str(value))
    return item


def font(run, size, color, bold=False, family='Songti SC'):
    run.font.name, run.font.size, run.font.bold = family, Pt(size), bold
    run.font.color.rgb = RGBColor.from_string(color)
    run._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), family)


def paragraph(cell, text, size, line, color, after=0, right=2.8, left=.62,
              first=False, bold=False, family='Songti SC'):
    p = cell.paragraphs[0] if first else cell.add_paragraph()
    fmt = p.paragraph_format
    fmt.line_spacing = Pt(line)
    fmt.space_before, fmt.space_after = Pt(0), Pt(after)
    fmt.left_indent, fmt.right_indent = Cm(left), Cm(right)
    fmt.keep_with_next = False
    p._p.get_or_add_pPr().append(element('snapToGrid', val='0'))
    font(p.add_run(text), size, color, bold, family)
    return p


def tiny(p):
    p.paragraph_format.line_spacing = Pt(1)
    p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(0)
    font(p.add_run(''), 1, '000000')


def background(p, art, x, y):
    inline = p.add_run().add_picture(str(art), width=Cm(W), height=Cm(H))._inline
    anchor = OxmlElement('wp:anchor')
    for key, value in dict(distT='0', distB='0', distL='0', distR='0', simplePos='0',
                           relativeHeight='0', behindDoc='1', locked='1',
                           layoutInCell='0', allowOverlap='1').items():
        anchor.set(key, value)
    simple = OxmlElement('wp:simplePos')
    simple.set('x', '0'); simple.set('y', '0'); anchor.append(simple)
    for axis, value in [('H', x), ('V', y)]:
        pos = OxmlElement('wp:position' + axis); pos.set('relativeFrom', 'page')
        off = OxmlElement('wp:posOffset'); off.text = str(int(Cm(value)))
        pos.append(off); anchor.append(pos)
    for tag in ['wp:extent', 'wp:effectExtent']:
        child = inline.find(qn(tag))
        if child is not None: anchor.append(child)
    anchor.append(OxmlElement('wp:wrapNone'))
    for tag in ['wp:docPr', 'wp:cNvGraphicFramePr', 'a:graphic']:
        child = inline.find(qn(tag))
        if child is not None: anchor.append(child)
    inline.getparent().replace(inline, anchor)


def load_records(path, limit):
    data = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(data, list) or not data:
        raise ValueError('Input must be a non-empty JSON array.')
    if limit is not None:
        if limit < 1: raise ValueError('--limit must be positive.')
        data = data[:limit]
    result = []
    for i, row in enumerate(data, 1):
        if not isinstance(row, dict) or not isinstance(row.get('comment'), str):
            raise ValueError(f'Entry {i}: comment must be text.')
        text = row['comment'].strip()
        if '\n' in text or '\r' in text or not 60 <= len(text) <= 90:
            raise ValueError(f'Entry {i}: one paragraph of 60–90 characters required; got {len(text)}.')
        if any(term in text for term in ['差', '烂', '愚笨', '垫底', '落后', '该生']):
            raise ValueError(f'Entry {i}: contains a prohibited description.')
        name = row.get('name') or ''
        if not isinstance(name, str) or any(c in name for c in '\n\r\t'):
            raise ValueError(f'Entry {i}: name must be a single-line string.')
        result.append(dict(comment=text, name=name.strip()))
    return result


def load_themes(path, requested):
    raw = json.loads(path.read_text(encoding='utf-8'))
    themes = raw.get('themes') if isinstance(raw, dict) else None
    if not isinstance(themes, list) or not themes:
        raise ValueError('Theme config must contain a non-empty themes array.')
    if requested:
        ids = set(requested.split(','))
        missing = ids - {t.get('id') for t in themes}
        if missing: raise ValueError(f'Unknown styles: {sorted(missing)}')
        themes = [t for t in themes if t['id'] in ids]
    result = []
    for item in themes:
        theme = dict(item)
        if not re.fullmatch(r'[a-z0-9][a-z0-9-]*', theme.get('id', '')):
            raise ValueError('Theme id must be lowercase letters, numbers and hyphens.')
        if not isinstance(theme.get('name'), str) or not theme['name'].strip():
            raise ValueError('Theme name is required.')
        art = Path(theme['background']).expanduser()
        if not art.is_absolute(): art = path.parent / art
        if not art.is_file(): raise FileNotFoundError(art)
        theme['background'] = str(art.resolve())
        for color, default in [('accent', '526B43'), ('body', '333333'), ('secondary', '777777')]:
            theme.setdefault(color, default)
            if not re.fullmatch(r'[0-9A-Fa-f]{6}', theme[color]):
                raise ValueError(f'{color} must be a six-digit hex color without #.')
        theme.setdefault('heading_font', 'Songti SC')
        theme.setdefault('body_font', 'Songti SC')
        result.append(theme)
    if len(set(t['id'] for t in result)) != len(result):
        raise ValueError('Theme IDs must be unique.')
    return result


def build(theme, records, year, path):
    doc = Document()
    normal = doc.styles['Normal']
    normal.font.name, normal.font.size = theme['body_font'], Pt(10.2)
    normal.paragraph_format.space_before = normal.paragraph_format.space_after = Pt(0)
    doc.core_properties.title = f'{year}老师寄语 {theme["name"]}'
    doc.core_properties.author = ''
    pages = [records[i:i + 8] for i in range(0, len(records), 8)]
    for page_index, items in enumerate(pages):
        sec = doc.sections[0] if page_index == 0 else doc.add_section(WD_SECTION_START.NEW_PAGE)
        if page_index:
            tiny(doc.paragraphs[-1])
            sec.header.is_linked_to_previous = sec.footer.is_linked_to_previous = False
        sec.page_width, sec.page_height = Cm(21), Cm(29.7)
        sec.top_margin = sec.bottom_margin = Cm(TOP_MARGIN)
        sec.left_margin = sec.right_margin = Cm(LEFT)
        sec.header_distance, sec.footer_distance = Cm(.3), Cm(.5)
        header = sec.header.paragraphs[0]; tiny(header)
        for i in range(len(items)):
            background(header, theme['background'], LEFT + i % 2 * (W + GX), TOP + i // 2 * (H + GY))
        tiny(sec.footer.paragraphs[0]); tiny(doc.add_paragraph())
        table = doc.add_table(rows=4, cols=2)
        table.alignment, table.autofit = WD_TABLE_ALIGNMENT.CENTER, False
        for col in table.columns: col.width = Cm(W)
        table._tbl.tblPr.append(element('tblInd', w='0', type='dxa'))
        for ri, row in enumerate(table.rows):
            row.height = Cm(H)
            row.height_rule = WD_ROW_HEIGHT_RULE.EXACTLY
            row._tr.get_or_add_trPr().append(element('cantSplit'))
            for ci, cell in enumerate(row.cells):
                cell.width = Cm(W)
                pr = cell._tc.get_or_add_tcPr()
                margins, borders = element('tcMar'), element('tcBorders')
                for side in ['top', 'left', 'bottom', 'right']:
                    margins.append(element(side, w='0', type='dxa'))
                    borders.append(element(side, val='nil'))
                pr.append(margins); pr.append(borders); tiny(cell.paragraphs[0])
        for i, item in enumerate(items):
            cell = table.cell(i // 2, i % 2)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            family = theme['body_font']
            paragraph(cell, '', 1, 10, theme['body'], first=True, family=family)
            paragraph(cell, f'{year}·老师寄语', 12.5, 18, theme['accent'], after=4,
                      right=.6, bold=True, family=theme['heading_font'])
            name = item['name'] if item['name'] else '________ '
            paragraph(cell, name + '同学：', 8.8, 11, theme['secondary'], after=5, family=family)
            estimated_lines = math.ceil(len(item['comment']) / 16)
            paragraph(cell, item['comment'], 10.2, 13.2, theme['body'],
                      after=4 + max(0, 6 - estimated_lines) * 13.2, family=family)
            paragraph(cell, SIGNATURE, 8.4, 10.5, theme['secondary'], left=2.0, family=family)
    tiny(doc.add_paragraph())
    apply_textboxes(doc, width=W, height=H, gap_x=GX, gap_y=GY, left=LEFT, top=TOP)
    doc.save(path)
    manifest = dict(year=year, title=f'{year}·老师寄语', signature=SIGNATURE,
                    theme=theme, total=len(records), pages=pages,
                    geometry=dict(left_cm=LEFT, top_cm=TOP, card_w_cm=W, card_h_cm=H,
                                  gap_x_cm=GX, gap_y_cm=GY, text_top_cm=1.5, text_bottom_cm=4.7))
    return manifest


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input', type=Path, default=SKILL / 'assets/comments.json')
    p.add_argument('--theme-config', type=Path, default=SKILL / 'assets/themes.json')
    p.add_argument('--styles', help='Comma-separated theme IDs; default sheep for bundled config, all themes for custom config.')
    p.add_argument('--output-dir', required=True, type=Path)
    p.add_argument('--prefix', help='Filename prefix; defaults to YEAR-老师寄语-v01.')
    p.add_argument('--year', default='2027')
    p.add_argument('--limit', type=int)
    args = p.parse_args()
    if not re.fullmatch(r'\d{4}', args.year): p.error('--year must contain four digits.')
    if args.prefix is None: args.prefix = f'{args.year}-老师寄语-v01'
    if not args.prefix or '/' in args.prefix or '\\' in args.prefix or args.prefix in ['.', '..']:
        p.error('--prefix must be a filename prefix without directories.')
    try:
        records = load_records(args.input.resolve(), args.limit)
        requested = args.styles
        if requested is None and args.theme_config.resolve() == (SKILL / 'assets/themes.json').resolve():
            requested = 'sheep'
        themes = load_themes(args.theme_config.resolve(), requested)
        targets = [(theme, args.output_dir.resolve() / f'{args.prefix}-{theme["id"]}') for theme in themes]
        for theme, stem in targets:
            for ext in ['.docx', '.manifest.json']:
                target = Path(str(stem) + ext)
                if target.exists(): raise FileExistsError(f'Refusing to overwrite: {target}')
        args.output_dir.mkdir(parents=True, exist_ok=True)
        for theme, stem in targets:
            docx = Path(str(stem) + '.docx')
            manifest = build(theme, records, args.year, docx)
            Path(str(stem) + '.manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
            print(json.dumps(dict(docx=str(docx), cards=len(records), pages=len(manifest['pages'])), ensure_ascii=False))
    except (ValueError, KeyError, OSError) as error:
        p.error(str(error))


if __name__ == '__main__':
    main()
