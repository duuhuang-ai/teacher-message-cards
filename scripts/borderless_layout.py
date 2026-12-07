"""Replace layout tables with editable, unfilled, unstroked Word textboxes."""
from copy import deepcopy
from pathlib import Path
import argparse
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from lxml import etree

V = 'urn:schemas-microsoft-com:vml'
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
W10 = 'urn:schemas-microsoft-com:office:word'


def apply_textboxes(doc, *, width=9.2, height=9.2 / 1.5, gap_x=.4, gap_y=.4,
                    left=1.1, top=(29.7 - 4 * (9.2 / 1.5) - 3 * .4) / 2):
    for page_index, table in enumerate(list(doc.tables)):
        anchor = OxmlElement('w:p')
        props = OxmlElement('w:pPr')
        spacing = OxmlElement('w:spacing')
        for key, val in {'before': '0', 'after': '0', 'line': '20', 'lineRule': 'exact'}.items():
            spacing.set(qn('w:' + key), val)
        props.append(spacing)
        anchor.append(props)
        for i in range(8):
            cell = table.cell(i // 2, i % 2)
            if not any((t.text or '').strip() for t in cell._tc.findall('.//' + qn('w:t'))):
                continue
            run = OxmlElement('w:r')
            pict = OxmlElement('w:pict')
            shape = etree.Element('{%s}rect' % V, nsmap={'v': V, 'w': W, 'w10': W10})
            shape.set('id', f'card_{page_index}_{i}')
            x = (left + (i % 2) * (width + gap_x)) * 72 / 2.54
            y = (top + (i // 2) * (height + gap_y)) * 72 / 2.54
            shape.set('style', f'position:absolute;margin-left:{x:.4f}pt;margin-top:{y:.4f}pt;'
                      f'width:{width * 72 / 2.54:.4f}pt;height:{height * 72 / 2.54:.4f}pt;'
                      'z-index:10;mso-position-horizontal-relative:page;mso-position-vertical-relative:page;'
                      'mso-wrap-style:square')
            shape.set('filled', 'f')
            shape.set('stroked', 'f')
            textbox = etree.SubElement(shape, '{%s}textbox' % V)
            textbox.set('inset', '0,0,0,0')
            content = OxmlElement('w:txbxContent')
            for p in cell.paragraphs:
                content.append(deepcopy(p._p))
            textbox.append(content)
            wrap = etree.SubElement(shape, '{%s}wrap' % W10)
            wrap.set('type', 'none')
            wrap.set('anchorx', 'page')
            wrap.set('anchory', 'page')
            pict.append(shape)
            run.append(pict)
            anchor.append(run)
        table._tbl.getparent().replace(table._tbl, anchor)
    assert not doc.tables
    return doc


def convert(src, dst):
    assert not dst.exists(), dst
    apply_textboxes(Document(src)).save(dst)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('source', type=Path)
    p.add_argument('destination', type=Path)
    args = p.parse_args()
    convert(args.source, args.destination)
