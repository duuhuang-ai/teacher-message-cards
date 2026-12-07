"""Verify editable card content and rendered PDF text coordinates."""
from pathlib import Path
from collections import Counter
import argparse
import json
import re
import xml.etree.ElementTree as ET
import zipfile


def normalize(text):
    return re.sub(r'\s+', '', text)


def verify(manifest, docx, bbox):
    if manifest.get('schema_version') == 2:
        return verify_ready_to_use(manifest, docx, bbox)
    ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
          'h': 'http://www.w3.org/1999/xhtml'}
    pages = manifest['pages']; title = manifest['title']; sign = manifest['signature']
    with zipfile.ZipFile(docx) as z:
        root = ET.fromstring(z.read('word/document.xml'))
    paragraphs = [''.join(t.text or '' for t in p.findall('.//w:t', ns)) for p in root.findall('.//w:p', ns)]
    assert paragraphs.count(title) == manifest['total'], 'Editable title count mismatch.'
    assert paragraphs.count(sign) == manifest['total'], 'Editable signature count mismatch.'
    expected = Counter(item['comment'] for page in pages for item in page)
    actual = Counter(t for t in paragraphs if t in expected)
    assert actual == expected, 'Editable body content mismatch.'
    rendered = ET.parse(bbox).findall('.//h:page', ns)
    assert len(rendered) == len(pages), f'PDF pages {len(rendered)} != expected {len(pages)}'
    cm = 72 / 2.54; g = manifest['geometry']
    for page_index, (pdf_page, items) in enumerate(zip(rendered, pages), 1):
        assert abs(float(pdf_page.get('width')) - 595.3) < 1, 'PDF must be A4.'
        assert abs(float(pdf_page.get('height')) - 841.89) < 1, 'PDF must be A4 portrait.'
        lines = [(''.join(''.join(w.itertext()) for w in line.findall('h:word', ns)),
                  float(line.get('xMin')), float(line.get('yMin')))
                 for line in pdf_page.findall('.//h:line', ns)]
        assert sum(normalize(t) == normalize(title) for t, x, y in lines) == len(items), f'Page {page_index}: heading count.'
        assert sum(normalize(t) == normalize(sign) for t, x, y in lines) == len(items), f'Page {page_index}: signature count.'
        for i, item in enumerate(items):
            x = (g['left_cm'] + i % 2 * (g['card_w_cm'] + g['gap_x_cm'])) * cm
            y = (g['top_cm'] + i // 2 * (g['card_h_cm'] + g['gap_y_cm'])) * cm
            body = ''.join(t for t, left, top in lines if x + .5 * cm < left < x + 6.6 * cm
                           and y + g['text_top_cm'] * cm < top < y + g['text_bottom_cm'] * cm
                           and normalize(t) != normalize(sign))
            assert normalize(body) == normalize(item['comment']), f'Page {page_index} card {i + 1}: body outside expected area or changed.'
            label = (item['name'] if item['name'] else '________ ') + '同学：'
            assert any(normalize(t) == normalize(label) and x < left < x + g['card_w_cm'] * cm
                       and y < top < y + 1.5 * cm for t, left, top in lines), f'Page {page_index} card {i + 1}: name label.'
    return dict(passed=True, pages=len(pages), cards=manifest['total'], exact_body_matches=manifest['total'])


def verify_ready_to_use(manifest, docx, bbox):
    ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
          'v': 'urn:schemas-microsoft-com:vml', 'h': 'http://www.w3.org/1999/xhtml'}
    pages = manifest['pages']; sign = manifest['signature']; g = manifest['geometry']
    records = [item for page in pages for item in page]
    assert len(records) == manifest['total'] and sign == '爱你的老师'
    with zipfile.ZipFile(docx) as z:
        root = ET.fromstring(z.read('word/document.xml'))
    boxes = root.findall('.//w:txbxContent', ns)
    shapes = root.findall('.//v:rect', ns)
    assert len(boxes) == len(shapes) == len(records), 'Editable card count mismatch.'
    assert not root.findall('.//w:tbl', ns), 'Layout must not retain tables.'
    for box, shape, item in zip(boxes, shapes, records):
        text = [''.join(t.text or '' for t in p.findall('.//w:t', ns))
                for p in box.findall('w:p', ns)]
        expected = ([item['card_title']] if item['card_title'] else []) + [item['comment'], sign]
        assert [t for t in text if t.strip()] == expected, 'Unexpected title, name blank, body or signature.'
        assert shape.get('filled') == 'f' and shape.get('stroked') == 'f'
        assert 'mso-wrap-style:square' in shape.get('style', ''), 'Internal wrapping missing.'
    rendered = ET.parse(bbox).findall('.//h:page', ns)
    assert len(rendered) == len(pages), f'PDF pages {len(rendered)} != expected {len(pages)}'
    cm = 72 / 2.54
    for page_index, (page, items) in enumerate(zip(rendered, pages), 1):
        assert abs(float(page.get('width')) - 595.3) < 1 and abs(float(page.get('height')) - 841.89) < 1, 'PDF must be A4 portrait.'
        lines = [(''.join(''.join(w.itertext()) for w in line.findall('h:word', ns)),
                  float(line.get('xMin')), float(line.get('yMin')),
                  float(line.get('xMax')), float(line.get('yMax')))
                 for line in page.findall('.//h:line', ns)]
        consumed = set()
        for i, item in enumerate(items):
            x = (g['left_cm'] + i % 2 * (g['card_w_cm'] + g['gap_x_cm'])) * cm
            y = (g['top_cm'] + i // 2 * (g['card_h_cm'] + g['gap_y_cm'])) * cm
            selected = [(j, t, left, top, right, bottom) for j, (t, left, top, right, bottom) in enumerate(lines)
                        if x <= left < x + g['card_w_cm'] * cm and y <= top < y + g['card_h_cm'] * cm]
            expected = item['card_title'] + item['comment'] + sign
            assert normalize(''.join(t for j, t, left, top, right, bottom in selected)) == normalize(expected), f'Page {page_index} card {i+1}: text changed, missing or overflowing.'
            assert sum(normalize(t) == normalize(sign) for j, t, left, top, right, bottom in selected) == 1
            for j, t, left, top, right, bottom in selected:
                assert left >= x + g['text_left_cm'] * cm - 2 and right <= x + g['text_right_cm'] * cm + 2, f'Page {page_index} card {i+1}: horizontal text overflow.'
                assert y + g['text_top_cm'] * cm - 2 <= top and bottom <= y + g['text_bottom_cm'] * cm + 2, f'Page {page_index} card {i+1}: vertical text overflow.'
                consumed.add(j)
        assert len(consumed) == len(lines), f'Page {page_index}: unexpected text outside cards.'
    return dict(passed=True, schema_version=2, layout=manifest['layout'], pages=len(pages),
                cards=len(records), exact_body_matches=len(records), ready_to_use=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--manifest', required=True, type=Path)
    p.add_argument('--docx', required=True, type=Path)
    p.add_argument('--bbox', required=True, type=Path)
    args = p.parse_args()
    result = verify(json.loads(args.manifest.read_text()), args.docx, args.bbox)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
