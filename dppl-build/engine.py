"""Mesin pembangun DPPL Tel-UTask.

Memakai SKPL Revisi C sebagai kerangka (style, sampul, header, footer, numbering),
lalu mengganti seluruh isi badan dokumen dengan konten DPPL.
"""
import os
import re
import shutil
import struct
import textwrap
import zipfile

from xmlsplit import split_body

COLOR = '<w:color w:val="000000"/>'


def esc(s):
    return (s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            .replace('"', '&quot;'))


# ---------------------------------------------------------------- run & paragraf
def runs(text, b=False, i=False, sz=None, color='000000'):
    """Teks dengan markup sederhana: **tebal**, //miring//."""
    out = []
    for part in re.split(r'(\*\*.+?\*\*|//.+?//)', text):
        if not part:
            continue
        bb, ii = b, i
        if part.startswith('**') and part.endswith('**'):
            part, bb = part[2:-2], True
        elif part.startswith('//') and part.endswith('//'):
            part, ii = part[2:-2], True
        rpr = ''
        if bb:
            rpr += '<w:b/><w:bCs/>'
        if ii:
            rpr += '<w:i/><w:iCs/>'
        rpr += f'<w:color w:val="{color}"/>'
        if sz:
            rpr += f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>'
        out.append(f'<w:r><w:rPr>{rpr}</w:rPr><w:t xml:space="preserve">{esc(part)}</w:t></w:r>')
    return ''.join(out)


def ppr(align='both', before=0, after=120, line=276, ind=None, keep_next=False,
        style=None, num=None, keep_lines=False, page_break_before=False):
    x = ''
    if style:
        x += f'<w:pStyle w:val="{style}"/>'
    if keep_next:
        x += '<w:keepNext/>'
    if keep_lines:
        x += '<w:keepLines/>'
    if page_break_before:
        x += '<w:pageBreakBefore/>'
    if num:
        x += f'<w:numPr><w:ilvl w:val="{num[1]}"/><w:numId w:val="{num[0]}"/></w:numPr>'
    x += f'<w:spacing w:before="{before}" w:after="{after}" w:line="{line}" w:lineRule="auto"/>'
    if ind:
        x += '<w:ind ' + ' '.join(f'w:{k}="{v}"' for k, v in ind.items()) + '/>'
    if align:
        x += f'<w:jc w:val="{align}"/>'
    return f'<w:pPr>{x}</w:pPr>'


def bungkus(lines, lebar=70):
    """Pecah baris kode yang panjang dengan indentasi lanjutan yang rapi."""
    for ln in lines:
        if len(ln) <= lebar:
            yield ln
            continue
        ind = ln[:len(ln) - len(ln.lstrip())]
        kode, sep, komentar = ln.partition('   //')
        if sep and kode.strip():                     # komentar di ujung baris: naikkan ke atasnya
            yield from bungkus([f'{ind}// {komentar.strip()}', kode.rstrip()], lebar)
            continue
        isi = ln.lstrip()
        lanjut = ind + next((p for p in ('// ', '-- ') if isi.startswith(p)), '    ')
        yield from textwrap.wrap(isi, width=lebar, initial_indent=ind, subsequent_indent=lanjut,
                                 break_long_words=False, break_on_hyphens=False)


class Doc:
    def __init__(self, skpl_docx, workdir):
        self.src = skpl_docx
        self.work = workdir
        self.body = []
        self.images = []          # (rid, nama_file, path)
        self.tab_no = {}          # nomor tabel per bab
        self.fig_no = {}
        self.bab = 0
        self._rid = 900
        self._docpr = 5000

    # --------------------------------------------------------- blok dasar
    def add(self, xml):
        self.body.append(xml)

    def p(self, text, **kw):
        sz = kw.pop('sz', None)
        b = kw.pop('b', False)
        i = kw.pop('i', False)
        self.add(f'<w:p>{ppr(**kw)}{runs(text, b=b, i=i, sz=sz)}</w:p>')

    def page_break(self):
        self.add('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')

    def h(self, level, text):
        """Judul bernomor (Heading1-4, numId 6 seperti SKPL)."""
        if level == 1:
            self.bab += 1
        extra = ''
        if level == 4:
            extra = ('<w:tabs><w:tab w:val="left" w:pos="1260"/></w:tabs>'
                     '<w:spacing w:before="240" w:after="120" w:line="276" w:lineRule="auto"/>'
                     '<w:jc w:val="left"/>')
            rpr = '<w:rPr><w:b/><w:bCs/><w:i w:val="0"/><w:sz w:val="24"/><w:szCs w:val="24"/></w:rPr>'
        else:
            rpr = ''
        self.add(f'<w:p><w:pPr><w:pStyle w:val="Heading{level}"/><w:keepNext/>'
                 f'<w:numPr><w:ilvl w:val="{level-1}"/><w:numId w:val="6"/></w:numPr>{extra}</w:pPr>'
                 f'<w:r>{rpr}<w:t xml:space="preserve">{esc(text)}</w:t></w:r></w:p>')

    def h_plain(self, text):
        """Judul tanpa nomor (Daftar Isi, dsb.), tetap masuk daftar isi."""
        self.add('<w:p><w:pPr><w:pStyle w:val="Heading1"/><w:numPr><w:ilvl w:val="0"/>'
                 '<w:numId w:val="0"/></w:numPr><w:jc w:val="center"/></w:pPr>'
                 f'<w:r><w:t xml:space="preserve">{esc(text)}</w:t></w:r></w:p>')

    def subjudul(self, text):
        """Judul kecil tebal tanpa nomor di dalam subbab."""
        self.p(f'**{text}**', align='left', before=120, after=60, keep_next=True)

    def bullet(self, text, level=0):
        ind = {'left': str(720 + 360 * level), 'hanging': '360'}
        self.add(f'<w:p>{ppr(after=60, num=(7, 0), ind=ind)}{runs(text)}</w:p>')

    def numbered(self, items, start=1, indent=720):
        for k, t in enumerate(items, start):
            self.add(f'<w:p>{ppr(after=60, ind={"left": str(indent), "hanging": "360"})}'
                     f'{runs(f"{k}.")}<w:r><w:tab/></w:r>{runs(t)}</w:p>')

    def ref(self, text):
        self.add(f'<w:p>{ppr(after=60, num=(8, 0))}{runs(text)}</w:p>')

    def code(self, lines):
        """Blok algoritma/query dengan huruf Courier New."""
        for ln in bungkus(lines):
            self.add('<w:p><w:pPr><w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/>'
                     '<w:ind w:left="720"/></w:pPr><w:r><w:rPr><w:rFonts w:ascii="Courier New" '
                     'w:hAnsi="Courier New" w:cs="Courier New"/><w:color w:val="000000"/>'
                     '<w:sz w:val="20"/><w:szCs w:val="20"/></w:rPr>'
                     f'<w:t xml:space="preserve">{esc(ln) if ln else " "}</w:t></w:r></w:p>')
        self.p('', after=60)

    # --------------------------------------------------------- keterangan
    def cap_tabel(self, text):
        n = self.tab_no.get(self.bab, 0) + 1
        self.tab_no[self.bab] = n
        label = f'Tabel {self.bab}.{n}'
        self.add(f'<w:p><w:pPr><w:pStyle w:val="KeteranganTabel"/></w:pPr>'
                 f'{runs(label, b=True, sz=20)}{runs(" " + text, sz=20)}</w:p>')
        return label

    def cap_gambar(self, text):
        n = self.fig_no.get(self.bab, 0) + 1
        self.fig_no[self.bab] = n
        label = f'Gambar {self.bab}.{n}'
        self.add(f'<w:p><w:pPr><w:pStyle w:val="KeteranganGambar"/></w:pPr>'
                 f'{runs(label, b=True, sz=20)}{runs(" " + text, sz=20)}</w:p>')
        return label

    # --------------------------------------------------------- halaman landscape
    def _sisip_sect(self, tag):
        """Akhiri section pada paragraf terakhir (sectPr diisi saat build)."""
        last = self.body[-1] if self.body else ''
        if last.startswith('<w:p>') and last.count('<w:p>') == 1 and '</w:pPr>' in last:
            i = last.index('</w:pPr>')
            self.body[-1] = last[:i] + tag + last[i:]
        else:
            self.add(f'<w:p><w:pPr>{tag}</w:pPr></w:p>')

    def landscape_mulai(self):
        """Halaman portrait berakhir di sini; konten berikutnya di halaman landscape."""
        self._sisip_sect('@@SECT_PORTRAIT@@')

    def landscape_selesai(self):
        """Halaman landscape berakhir pada paragraf terakhir (biasanya keterangan gambar)."""
        self._sisip_sect('@@SECT_LANDSCAPE@@')

    def next_tabel(self):
        return f'Tabel {self.bab}.{self.tab_no.get(self.bab, 0) + 1}'

    def next_gambar(self):
        return f'Gambar {self.bab}.{self.fig_no.get(self.bab, 0) + 1}'

    # --------------------------------------------------------- tabel
    def table(self, header, rows, widths, sz=22, header_fill='D9D9D9', center_cols=(), keep_rows=()):
        """rows: list baris; sel = str atau dict(text, span, b, fill, align)."""
        total = sum(widths)
        grid = ''.join(f'<w:gridCol w:w="{w}"/>' for w in widths)
        bd = ''.join(f'<w:{s} w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
                     for s in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'))
        x = (f'<w:tbl><w:tblPr><w:tblW w:w="{total}" w:type="dxa"/><w:jc w:val="center"/>'
             f'<w:tblBorders>{bd}</w:tblBorders><w:tblLayout w:type="fixed"/>'
             '<w:tblCellMar><w:left w:w="80" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar>'
             f'<w:tblLook w:val="0400"/></w:tblPr><w:tblGrid>{grid}</w:tblGrid>')
        allrows = []
        if header:
            allrows.append(('H', header))
        allrows += [('B', r) for r in rows]
        if not keep_rows and len(allrows) <= 20:      # tabel pendek tidak dipotong antarhalaman
            keep_rows = range(len(allrows) - 1)
        for i_baris, (kind, row) in enumerate(allrows):
            trpr = '<w:cantSplit/>' + ('<w:tblHeader/>' if kind == 'H' else '')
            x += f'<w:tr><w:trPr>{trpr}</w:trPr>'
            col = 0
            for cell in row:
                if not isinstance(cell, dict):
                    cell = {'text': cell}
                span = cell.get('span', 1)
                w = sum(widths[col:col + span])
                fill = cell.get('fill', header_fill if kind == 'H' else None)
                tcpr = f'<w:tcW w:w="{w}" w:type="dxa"/>'
                if span > 1:
                    tcpr += f'<w:gridSpan w:val="{span}"/>'
                if fill:
                    tcpr += f'<w:shd w:val="clear" w:color="auto" w:fill="{fill}"/>'
                if cell.get('vmerge'):
                    tcpr += f'<w:vMerge w:val="{cell["vmerge"]}"/>' if cell['vmerge'] == 'restart' else '<w:vMerge/>'
                align = cell.get('align', 'center' if (kind == 'H' or col in center_cols) else 'left')
                b = cell.get('b', kind == 'H')
                paras = ''
                for line in str(cell.get('text', '')).split('\n'):
                    paras += ('<w:p><w:pPr>' + ('<w:keepNext/>' if i_baris in keep_rows else '') +
                              f'<w:spacing w:before="20" w:after="20" w:line="240" '
                              f'w:lineRule="auto"/><w:jc w:val="{align}"/></w:pPr>'
                              f'{runs(line, b=b, i=cell.get("i", False), sz=sz)}</w:p>')
                x += f'<w:tc><w:tcPr>{tcpr}</w:tcPr>{paras}</w:tc>'
                col += span
            x += '</w:tr>'
        x += '</w:tbl>'
        self.add(x)
        self.p('', after=60, line=240)

    # --------------------------------------------------------- gambar
    def image(self, path, width_in=6.0, max_h_in=8.3):
        with open(path, 'rb') as f:
            head = f.read(24)
        w_px, h_px = struct.unpack('>II', head[16:24])
        cx = int(width_in * 914400)
        cy = int(cx * h_px / w_px)
        if cy > max_h_in * 914400:
            cy = int(max_h_in * 914400)
            cx = int(cy * w_px / h_px)
        self._rid += 1
        self._docpr += 1
        rid = f'rId{self._rid}'
        name = f'dppl_{self._rid}.png'
        self.images.append((rid, name, path))
        self.add(
            '<w:p><w:pPr><w:keepNext/><w:spacing w:before="120" w:after="60" w:line="240" w:lineRule="auto"/><w:jc w:val="center"/></w:pPr>'
            '<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
            f'<wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="{self._docpr}" name="Gambar {self._docpr}"/>'
            '<wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
            '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
            '<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            f'<pic:nvPicPr><pic:cNvPr id="{self._docpr}" name="{name}"/><pic:cNvPicPr/></pic:nvPicPr>'
            f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'
            '</a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>')

    def placeholder(self, text, height_in=3.0):
        """Kotak bergaris putus-putus sebagai tempat gambar yang diisi tim."""
        h = int(height_in * 1440)
        bd = ''.join(f'<w:{s} w:val="dashed" w:sz="8" w:space="0" w:color="7F7F7F"/>'
                     for s in ('top', 'left', 'bottom', 'right'))
        self.add(
            f'<w:tbl><w:tblPr><w:tblW w:w="5400" w:type="dxa"/><w:jc w:val="center"/>'
            f'<w:tblBorders>{bd}</w:tblBorders><w:tblLayout w:type="fixed"/></w:tblPr>'
            '<w:tblGrid><w:gridCol w:w="5400"/></w:tblGrid>'
            f'<w:tr><w:trPr><w:cantSplit/><w:trHeight w:val="{h}" w:hRule="exact"/></w:trPr>'
            '<w:tc><w:tcPr><w:tcW w:w="5400" w:type="dxa"/><w:shd w:val="clear" w:color="auto" w:fill="F2F2F2"/>'
            '<w:vAlign w:val="center"/></w:tcPr>'
            f'<w:p><w:pPr><w:keepNext/><w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/><w:jc w:val="center"/></w:pPr>{runs(text, i=True, sz=22, color="595959")}</w:p>'
            '</w:tc></w:tr></w:tbl>')

    # --------------------------------------------------------- field daftar isi
    def toc(self, instr):
        self.add('<w:p><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr>'
                 '<w:r><w:fldChar w:fldCharType="begin" w:dirty="true"/></w:r>'
                 f'<w:r><w:instrText xml:space="preserve"> {esc(instr)} </w:instrText></w:r>'
                 '<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
                 '<w:r><w:t>Klik kanan lalu pilih Update Field untuk memperbarui daftar.</w:t></w:r>'
                 '<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>')

    # --------------------------------------------------------- simpan
    def build(self, out_docx, cover_fix):
        """cover_fix(items) -> list xml sampul (elemen 0..12 SKPL yang sudah diubah)."""
        if os.path.exists(self.work):
            shutil.rmtree(self.work)
        with zipfile.ZipFile(self.src) as z:
            z.extractall(self.work)
        wd = os.path.join(self.work, 'word')
        doc_path = os.path.join(wd, 'document.xml')
        xml = open(doc_path, encoding='utf-8').read()
        head, items, tail = split_body(xml)
        sect = items[-1]
        cover = cover_fix(items[:13])
        new = head + ''.join(cover) + ''.join(self.body) + sect + tail
        sect_p = re.sub(r'<w:type w:val="[^"]*"/>', '', sect).replace(
            '<w:pgSz ', '<w:type w:val="nextPage"/><w:pgSz ', 1)
        sect_l = re.sub(r'<w:pgSz [^>]*/>',
                        '<w:pgSz w:w="15840" w:h="12240" w:orient="landscape"/>', sect_p)
        new = new.replace('@@SECT_PORTRAIT@@', sect_p).replace('@@SECT_LANDSCAPE@@', sect_l)
        # section terakhir (setelah halaman landscape) harus mulai di halaman baru
        if sect_l in new:
            new = new[:len(new) - len(sect + tail)] + sect_p + tail
        open(doc_path, 'w', encoding='utf-8').write(new)

        # footer: kode dokumen
        for fn in os.listdir(wd):
            if fn.startswith(('footer', 'header')) and fn.endswith('.xml'):
                fp = os.path.join(wd, fn)
                s = open(fp, encoding='utf-8').read().replace('SKPL-TUT-01', 'DPPL-TUT-01')
                # tabel footer diratakan tengah agar rapi juga pada halaman landscape
                s = re.sub(r'(<w:tblW [^>]*/>)(?!<w:jc )', r'\1<w:jc w:val="center"/>', s)
                open(fp, 'w', encoding='utf-8').write(s)

        # style keterangan tabel & gambar
        sp = os.path.join(wd, 'styles.xml')
        st = open(sp, encoding='utf-8').read()
        extra = (
            '<w:style w:type="paragraph" w:customStyle="1" w:styleId="KeteranganTabel">'
            '<w:name w:val="Keterangan Tabel"/><w:basedOn w:val="Normal"/><w:qFormat/>'
            '<w:pPr><w:keepNext/><w:spacing w:before="120" w:after="120" w:line="276" w:lineRule="auto"/>'
            '<w:jc w:val="center"/></w:pPr><w:rPr><w:sz w:val="20"/><w:szCs w:val="20"/></w:rPr></w:style>'
            '<w:style w:type="paragraph" w:customStyle="1" w:styleId="KeteranganGambar">'
            '<w:name w:val="Keterangan Gambar"/><w:basedOn w:val="Normal"/><w:qFormat/>'
            '<w:pPr><w:spacing w:before="60" w:after="200" w:line="276" w:lineRule="auto"/>'
            '<w:jc w:val="center"/></w:pPr><w:rPr><w:sz w:val="20"/><w:szCs w:val="20"/></w:rPr></w:style>')
        st = st.replace('</w:styles>', extra + '</w:styles>')
        open(sp, 'w', encoding='utf-8').write(st)

        # relasi: buang gambar SKPL yang tidak dipakai, tambah gambar DPPL
        rp = os.path.join(wd, '_rels', 'document.xml.rels')
        rels = open(rp, encoding='utf-8').read()
        used = set(re.findall(r'r:(?:embed|id|link)="([^"]+)"', new))
        keep = []
        for m in re.finditer(r'<Relationship [^>]*/>', rels):
            r = m.group(0)
            rid = re.search(r'Id="([^"]+)"', r).group(1)
            if '/image"' in r and rid not in used:
                tgt = re.search(r'Target="([^"]+)"', r).group(1)
                fp = os.path.join(wd, tgt)
                if os.path.exists(fp):
                    os.remove(fp)
                continue
            keep.append(r)
        os.makedirs(os.path.join(wd, 'media'), exist_ok=True)
        for rid, name, path in self.images:
            shutil.copy(path, os.path.join(wd, 'media', name))
            keep.append(f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/'
                        f'officeDocument/2006/relationships/image" Target="media/{name}"/>')
        rels = re.sub(r'<Relationships([^>]*)>.*</Relationships>',
                      lambda m: f'<Relationships{m.group(1)}>' + ''.join(keep) + '</Relationships>',
                      rels, flags=re.S)
        open(rp, 'w', encoding='utf-8').write(rels)

        ct = os.path.join(self.work, '[Content_Types].xml')
        c = open(ct, encoding='utf-8').read()
        if 'Extension="png"' not in c:
            c = c.replace('<Default ', '<Default Extension="png" ContentType="image/png"/><Default ', 1)
            open(ct, 'w', encoding='utf-8').write(c)

        # metadata
        core = os.path.join(self.work, 'docProps', 'core.xml')
        if os.path.exists(core):
            s = open(core, encoding='utf-8').read()
            s = re.sub(r'<dc:title>.*?</dc:title>', '<dc:title>DPPL Tel-UTask</dc:title>', s)
            open(core, 'w', encoding='utf-8').write(s)

        if os.path.exists(out_docx):
            os.remove(out_docx)
        with zipfile.ZipFile(out_docx, 'w', zipfile.ZIP_DEFLATED) as z:
            for root, _, files in os.walk(self.work):
                for fn in files:
                    full = os.path.join(root, fn)
                    z.write(full, os.path.relpath(full, self.work).replace(os.sep, '/'))
