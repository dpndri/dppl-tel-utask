"""Class diagram perancangan DPPL: kelas entity SKPL + operasi dari sequence diagram, tata letak rapat.

Sumber kelas, atribut, dan operasi dasar: diagram/ClassDiagram_Tel-UTask.drawio (milik SKPL, tidak diubah).
"""
import html
import re

F = 13                       # ukuran huruf
LH, TH, W = 16, 22, 170      # tinggi baris, tinggi judul, lebar kotak
FONT = f'fontFamily=Helvetica;fontSize={F};'

# posisi kiri-atas tiap kelas
POS = {
    'SesiLogin': (0, 40), 'Pengguna': (0, 232), 'Admin': (0, 420),
    'KRS': (230, 40), 'Mahasiswa': (230, 232), 'KetuaKelompok': (230, 500), 'KelompokTugasBesar': (230, 625),
    'DetailKRS': (500, 100), 'KetuaKelas': (500, 500), 'AnggotaKelompok': (500, 625),
    'MataKuliah': (770, 20), 'Tugas': (770, 185), 'SubTugas': (770, 675),
    'Pengingat': (1030, 130), 'RekomendasiPrioritas': (1030, 325), 'AnalitikTugas': (1030, 450),
}


def baca_kelas(src):
    """{nama: (atribut, operasi)} dari file draw.io SKPL."""
    s = open(src, encoding='utf-8').read()
    cell = []
    for c in re.findall(r'<mxCell ([^>]*?)/?>', s):
        cell.append({k: html.unescape(v) for k, v in re.findall(r'(\w+)="([^"]*)"', c)})
    baris = lambda v: [x.strip() for x in re.sub(r'<[^>]+>', '\n', v).split('\n') if x.strip()]
    kelas = {}
    for c in cell:
        i = c.get('id', '')
        if c.get('vertex') and c.get('parent') == '1' and i != 'title' and c.get('value'):
            nama = baris(c['value'])[0]
            anak = {x['id']: baris(x.get('value', '')) for x in cell if x.get('parent') == i and x.get('id')}
            kelas[nama] = (anak.get(i + '_a', []), anak.get(i + '_m', []))
    return kelas


def buat(src, path, tambahan, atribut=None):
    """Tulis diagram ke path. tambahan = {kelas: [operasi]} dari sequence diagram."""
    kelas = baca_kelas(src)
    missing = set(POS) ^ set(kelas)
    if missing:
        raise ValueError(f'kelas tidak cocok dengan tata letak: {missing}')
    for nama, daftar in (atribut or {}).items():
        kelas[nama][0].extend('+ ' + a for a in daftar)
    ditambah = 0
    for nama, ops in tambahan.items():
        attr, lama = kelas[nama]
        ada = {o.split('(')[0] for o in lama}
        for o in ops:
            if o.split('(')[0] not in ada:
                lama.append(o.split('(')[0] + '()')
                ada.add(o.split('(')[0])
                ditambah += 1

    cells = []

    def cid():
        return f'k{len(cells) + 2}'

    def vertex(value, style, x, y, w, h, parent='1', i=None):
        i = i or cid()
        cells.append(f'<mxCell id="{i}" value="{html.escape(value)}" style="{style}" vertex="1" parent="{parent}">'
                     f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        return i

    def edge(pts, style):
        mid = ''.join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in pts[1:-1])
        cells.append(f'<mxCell id="{cid()}" style="html=1;rounded=0;{style}" edge="1" parent="1">'
                     f'<mxGeometry relative="1" as="geometry">'
                     f'<mxPoint x="{pts[0][0]}" y="{pts[0][1]}" as="sourcePoint"/>'
                     f'<mxPoint x="{pts[-1][0]}" y="{pts[-1][1]}" as="targetPoint"/>'
                     + (f'<Array as="points">{mid}</Array>' if mid else '') + '</mxGeometry></mxCell>')

    def teks(t, x, y, w=40, bold=False, align='center'):
        vertex(t, f'text;html=1;align={align};verticalAlign=middle;{FONT}' + ('fontStyle=1;' if bold else '')
               + ('labelBackgroundColor=#ffffff;' if bold else ''), x, y, w, 16)

    tinggi = {}
    for nama, (attr, ops) in kelas.items():
        ha, hm = len(attr) * LH + 8, len(ops) * LH + 8
        tinggi[nama] = TH + ha + hm

    bawah = lambda n: POS[n][1] + tinggi[n]
    # garis relasi (digambar dulu supaya kotak berada di atasnya)
    plain = 'endArrow=none;'
    gen = 'endArrow=block;endFill=0;endSize=12;'
    edge([(85, bawah('SesiLogin')), (85, 232)], plain)
    teks('0..*', 87, bawah('SesiLogin') + 2); teks('1', 87, 214, 16); teks('memiliki', 20, 196, 70, True)
    edge([(230, 280), (170, 280)], gen)
    edge([(85, 420), (85, bawah('Pengguna'))], gen)
    edge([(315, 500), (315, bawah('Mahasiswa'))], gen)
    edge([(585, 500), (585, 478), (315, 478), (315, bawah('Mahasiswa'))], gen)
    edge([(315, bawah('KRS')), (315, 232)], plain)
    teks('0..*', 317, bawah('KRS') + 2); teks('1', 317, 214, 16); teks('dimiliki oleh', 225, 180, 88, True, 'right')
    edge([(400, 70), (770, 70)], plain)
    teks('0..*', 404, 52); teks('1..*', 726, 52); teks('memuat', 448, 52, 70, True)
    edge([(585, 100), (585, 70)], 'endArrow=none;dashed=1;')
    edge([(400, 270), (770, 270)], plain)
    teks('1', 406, 252, 16); teks('0..*', 726, 252); teks('mengelola', 545, 262, 80, True)
    edge([(855, bawah('MataKuliah')), (855, 185)], plain)
    teks('1', 857, bawah('MataKuliah') + 1, 16); teks('0..*', 857, 168); teks('memiliki', 783, 153, 70, True)
    edge([(670, 530), (720, 530), (720, 440), (770, 440)], plain)
    teks('0..1', 672, 532); teks('0..*', 732, 422); teks('mencatat', 678, 477, 76, True)
    edge([(1030, 225), (940, 225)], plain)
    teks('0..*', 1000, 227, 30); teks('1', 944, 227, 16); teks('dijadwalkan', 941, 207, 88, True)
    edge([(855, bawah('Tugas')), (855, 675)], 'startArrow=diamondThin;startFill=1;startSize=16;endArrow=none;')
    teks('1', 857, bawah('Tugas') + 6, 16); teks('0..*', 857, 658); teks('terdiri atas', 880, bawah('Tugas') + 14, 90, True)
    edge([(1030, 350), (940, 350)], plain)
    teks('0..1', 1000, 352, 30); teks('1', 944, 352, 16); teks('mengurutkan', 941, 332, 88, True)
    edge([(1030, 500), (940, 500)], plain)
    teks('0..*', 1000, 502, 30); teks('0..*', 944, 502, 30); teks('menganalisis', 941, 482, 88, True)
    edge([(770, 705), (670, 705)], plain)
    teks('0..*', 722, 707, 30); teks('0..1', 674, 707, 30)
    teks('ditugaskan', 673, 672, 80, True); teks('kepada', 673, 687, 80, True)
    edge([(400, 675), (500, 675)], plain)
    teks('1', 404, 677, 16); teks('1..*', 468, 677, 30); teks('beranggotakan', 401, 657, 98, True)
    edge([(315, bawah('KetuaKelompok')), (315, 625)], plain)
    teks('1', 317, bawah('KetuaKelompok') + 1, 16); teks('0..*', 317, 607); teks('mengetuai', 232, 597, 80, True, 'right')
    edge([(585, 625), (585, 597), (440, 597), (440, 335), (400, 335)], plain)
    teks('0..*', 587, 607); teks('1', 406, 337, 16); teks('merujuk ke', 470, 579, 80, True)
    y_bawah = bawah('KelompokTugasBesar') + 28
    y_tugas = bawah('Tugas') - 15
    edge([(315, bawah('KelompokTugasBesar')), (315, y_bawah), (757, y_bawah), (757, y_tugas), (770, y_tugas)], plain)
    teks('0..1', 318, y_bawah - 18); teks('1', 755, y_tugas - 18, 14); teks('mengerjakan', 480, y_bawah - 8, 90, True)

    for nama, (attr, ops) in kelas.items():
        x, y = POS[nama]
        judul = f'<i>{nama}</i>' if nama == 'Pengguna' else nama
        ha, hm = len(attr) * LH + 8, len(ops) * LH + 8
        kotak = f'html=1;rounded=0;fillColor=#ffffff;strokeColor=#000000;{FONT}'
        isi = kotak + 'align=left;verticalAlign=top;spacingLeft=4;spacingTop=-2;'
        vertex(judul, kotak + 'fontStyle=1;', x, y, W, TH)
        vertex('<br>'.join(html.escape(a) for a in attr), isi, x, y + TH, W, ha)
        vertex('<br>'.join(html.escape(o) for o in ops), isi, x, y + TH + ha, W, hm)

    xml = ('<mxfile host="drawio"><diagram name="Class Diagram Perancangan Tel-UTask" id="cd">'
           '<mxGraphModel grid="0" page="1" pageWidth="1220" pageHeight="800">'
           f'<root><mxCell id="0"/><mxCell id="1" parent="0"/>{"".join(cells)}</root></mxGraphModel></diagram></mxfile>')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(xml)
    return ditambah
