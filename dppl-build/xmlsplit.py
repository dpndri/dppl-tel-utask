"""Pemecah elemen tingkat atas <w:body> pada document.xml (tanpa lxml)."""
import re

TAG = re.compile(r'<(/?)(w:[A-Za-z]+)([^>]*?)(/?)>')


def split_body(xml):
    i = xml.index('<w:body>') + len('<w:body>')
    j = xml.rindex('</w:body>')
    body = xml[i:j]
    items, depth, start = [], 0, 0
    for m in TAG.finditer(body):
        close, _, _, selfc = m.groups()
        if close:
            depth -= 1
        elif not selfc:
            depth += 1
        if depth == 0:
            items.append(body[start:m.end()])
            start = m.end()
    return xml[:i], items, xml[j:]
