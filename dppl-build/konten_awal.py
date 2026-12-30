"""Sampul dan halaman awal DPPL (Daftar Perubahan s.d. Daftar Gambar)."""
import re

TANGGAL = '12 Desember 2026'


def cover_fix(items):
    """Ubah elemen sampul SKPL (0..12) menjadi sampul DPPL."""
    out = []
    for k, x in enumerate(items):
        if k == 0:
            x = x.replace('<w:t>SKPL</w:t>', '<w:t>DPPL</w:t>')
            x = re.sub(r'>SKPL<', '>DPPL<', x)
        if k == 1:
            x = x.replace('SPESIFIKASI KEBUTUHAN PERANGKAT LUNAK',
                          'DESKRIPSI PERANCANGAN PERANGKAT LUNAK')
        if k == 12:
            x = x.replace('SKPL-TUT-01', 'DPPL-TUT-01')
            x, n = re.subn(r'(<w:t(?: [^>]*)?>)C(</w:t>)', r'\g<1>-\g<2>', x, count=1)
            assert n == 1, 'teks revisi C tidak ditemukan'
            x = x.replace('Tgl: 12 Desember 2026', f'Tgl: {TANGGAL}')
        out.append(x)
    # kotak kepala sampul dalam: isi "Halaman <#>/<jml #>" dengan field
    fld = lambda f: (f'<w:fldSimple w:instr=" {f} \\* MERGEFORMAT "><w:r><w:rPr><w:sz w:val="22"/></w:rPr>'
                     '<w:t>1</w:t></w:r></w:fldSimple>')
    # SKPL sudah memuat field nomor halaman pada sel ini; field-nya ikut tersalin apa adanya
    n = sum('NUMPAGES' in x for x in out)
    for k, x in enumerate(out if not n else []):
        x, m = re.subn(r'(<w:t>Halaman</w:t></w:r>)(</w:p>)',
                       lambda g: g.group(1) + '<w:r><w:rPr><w:sz w:val="22"/></w:rPr><w:t xml:space="preserve"> </w:t></w:r>'
                       + fld('PAGE') + '<w:r><w:rPr><w:sz w:val="22"/></w:rPr><w:t>/</w:t></w:r>' + fld('NUMPAGES')
                       + g.group(2), x, count=1)
        out[k] = x
        n += m
    assert n == 1, f'sel Halaman pada sampul: {n}'
    joined = ''.join(out)
    assert 'SKPL' not in re.sub(r'<[^>]+>', '', joined), 'masih ada teks SKPL di sampul'
    return out


def halaman_awal(d):
    d.page_break()
    d.h_plain('Daftar Perubahan')
    d.table(['Revisi', 'Deskripsi'],
            [[r, ''] for r in 'ABCDEFG'],
            [1200, 8160], sz=22, center_cols=(0,))
    idx = ['-', 'A', 'B', 'C', 'D', 'E', 'F', 'G']
    d.table(['INDEX'] + idx,
            [['TGL', '12/12/2026'] + [''] * 7,
             ['Ditulis oleh', 'Tim Tel-UTask'] + [''] * 7,
             ['Diperiksa oleh'] + [''] * 8,
             ['Disetujui oleh'] + [''] * 8],
            [1500, 1300] + [937] * 7, sz=20, center_cols=tuple(range(1, 9)))

    d.page_break()
    d.h_plain('Daftar Halaman Perubahan')
    d.table(['Halaman', 'Revisi', 'Halaman', 'Revisi'],
            [['', '', '', ''] for _ in range(12)],
            [2340] * 4, sz=22)

    d.page_break()
    d.h_plain('Daftar Isi')
    d.toc('TOC \\o "1-4" \\h \\z \\u')

    d.page_break()
    d.h_plain('Daftar Tabel')
    d.toc('TOC \\h \\z \\t "Keterangan Tabel,1"')

    d.page_break()
    d.h_plain('Daftar Gambar')
    d.toc('TOC \\h \\z \\t "Keterangan Gambar,1"')
