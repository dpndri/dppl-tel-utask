"""Generator sequence diagram draw.io untuk DPPL Tel-UTask.

Spesifikasi:
  parts : [(id, label, jenis)]  jenis = actor | boundary | control | entity
  steps : daftar langkah:
     ('m', dari, ke, 'nama()')        pesan sinkron (bernomor otomatis)
     ('r', dari, ke, 'nilai')         pesan balik (garis putus-putus)
     ('s', objek, 'nama()')           pesan ke diri sendiri (bernomor)
     ('alt', [(guard, [langkah]), ...])
     ('opt', guard, [langkah])
     ('loop', guard, [langkah])
"""
import html
import os
import re
import subprocess

# Lokasi draw.io desktop; atur variabel lingkungan DRAWIO jika dipasang di tempat lain.
DRAWIO = os.environ.get('DRAWIO') or os.path.join(
    os.environ.get('LOCALAPPDATA', ''), 'Programs', 'draw.io', 'draw.io.exe')
SP = 175          # jarak antar-lifeline
X0 = 165          # ruang kiri untuk penanda langkah UCS
TOP = 40
HEAD_H = 95       # tinggi kepala lifeline (ikon + label)
DY = 36
AW = 5            # setengah lebar activation bar
FONT = 'fontFamily=Times New Roman;'


class Seq:
    def __init__(self, title, parts):
        self.title = title
        self.parts = parts
        self.xs = {pid: X0 + i * SP for i, (pid, _, _) in enumerate(parts)}
        self.cells = []
        self.n = 0
        self.num = 0
        self.y = TOP + HEAD_H + 22
        self.jenis = {pid: k for pid, _, k in parts}
        self.bar = []             # activation bar: [id, y_awal, y_akhir]
        self.tumpuk = []          # bar yang masih aktif (call stack)
        self.eks = None           # kode eksepsi cabang yang sedang digambar
        self.langkah = None       # langkah UCS terakhir yang sudah diberi penanda
        self.bar_lalu = None      # penerima pesan terakhir (untuk jarak label)

    def penanda(self, st):
        """Tulis 'UCS n' di tepi kiri saat diagram berpindah ke langkah scenario berikutnya."""
        kode = self.eks or str(st[-1])
        if kode != self.langkah:
            self.langkah = kode
            self.vertex(f'UCS {kode}', 'rounded=1;html=1;fillColor=#f2f2f2;strokeColor=#808080;'
                        'fontSize=14;fontStyle=1;' + FONT, 8, self.y - 17, 62, 20)

    # ------------------------------------------------------------ activation bar
    def _turun_ke(self, pid):
        """Tutup bar di atas pid; False jika pid tidak sedang aktif."""
        ids = [b[0] for b in self.tumpuk]
        if pid not in ids:
            return False
        del self.tumpuk[ids.index(pid) + 1:]
        return True

    def _aktif(self, pid, y0, y1):
        for b in self.tumpuk:
            if b[0] == pid:
                b[2] = max(b[2], y1)
                return
        b = [pid, y0, y1]
        self.bar.append(b)
        self.tumpuk.append(b)

    def _aktivasi(self, jenis, a, b, y):
        """Catat activation bar untuk pesan a -> b setinggi y. Aktor memakai bar pendek per pesan."""
        if self.jenis[a] == 'actor':
            self.tumpuk = []
            self.bar.append([a, y - 4, y + 16])
        else:
            if not self._turun_ke(a):
                self._aktif(a, y - 4, y + 12)
            self._aktif(a, y - 4, y + (18 if a == b else 4) + 6)
        if a == b:
            return
        if jenis == 'r' and b not in [x[0] for x in self.tumpuk]:
            return                # nilai balik ke objek yang tidak aktif tidak membuka bar baru
        if self.jenis[b] == 'actor':
            self.bar.append([b, y - 4, y + 16])
        else:
            self._aktif(b, y, y + 18 if jenis == 'm' else y + 4)
        if jenis == 'r':
            self._turun_ke(b)

    def _ujung(self, a, b):
        """Titik x panah dari a ke b, berhenti di tepi activation bar."""
        d = AW if self.xs[b] > self.xs[a] else -AW
        return self.xs[a] + d, self.xs[b] - d

    def _id(self):
        self.n += 1
        return f'c{self.n}'

    def vertex(self, value, style, x, y, w, h):
        self.cells.append(
            f'<mxCell id="{self._id()}" value="{html.escape(value)}" style="{style}" vertex="1" parent="1">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')

    def edge(self, value, style, p1, p2, pts=()):
        arr = ''
        if pts:
            arr = '<Array as="points">' + ''.join(f'<mxPoint x="{a}" y="{b}"/>' for a, b in pts) + '</Array>'
        self.cells.append(
            f'<mxCell id="{self._id()}" value="{html.escape(value)}" style="{style}" edge="1" parent="1">'
            f'<mxGeometry relative="1" as="geometry"><mxPoint x="{p1[0]}" y="{p1[1]}" as="sourcePoint"/>'
            f'<mxPoint x="{p2[0]}" y="{p2[1]}" as="targetPoint"/>{arr}</mxGeometry></mxCell>')

    # ------------------------------------------------------------ langkah
    def involved(self, steps):
        ids = set()
        for st in steps:
            k = st[0]
            if k in ('m', 'r'):
                ids |= {st[1], st[2]}
            elif k == 's':
                ids.add(st[1])
            elif k == 'alt':
                for _, sub in st[1]:
                    ids |= self.involved(sub)
            else:
                ids |= self.involved(st[2])
        return ids

    def semua_self(self, steps):
        """Daftar langkah 's' pada steps, termasuk di dalam fragmen bersarang."""
        hasil = []
        for st in steps:
            if st[0] == 's':
                hasil.append(st)
            elif st[0] == 'alt':
                for _, sub in st[1]:
                    hasil += self.semua_self(sub)
            elif st[0] in ('opt', 'loop'):
                hasil += self.semua_self(st[2])
        return hasil

    def ada_self(self, steps):
        """True jika ada pesan ke diri sendiri, termasuk di dalam fragmen bersarang."""
        for st in steps:
            k = st[0]
            if k == 's':
                return True
            if k == 'alt' and any(self.ada_self(sub) for _, sub in st[1]):
                return True
            if k in ('opt', 'loop') and self.ada_self(st[2]):
                return True
        return False

    def run(self, steps, depth=0):
        for st in steps:
            k = st[0]
            if k == 'm':
                # beri jarak bila label akan menimpa activation bar penerima pesan sebelumnya
                tengah = (self.xs[st[1]] + self.xs[st[2]]) / 2
                if (self.bar_lalu not in (None, st[1])
                        and abs(self.xs[self.bar_lalu] - tengah) < len(st[3]) * 3.8 + 14):
                    self.y += 16
                self.bar_lalu = st[2]
                self.penanda(st)
                self.num += 1
                self._aktivasi('m', st[1], st[2], self.y)
                a, b = self._ujung(st[1], st[2])
                self.edge(f'{self.num}: {st[3]}',
                          'html=1;endArrow=block;endFill=1;verticalAlign=bottom;fontSize=15;labelBackgroundColor=#ffffff;' + FONT,
                          (a, self.y), (b, self.y))
                self.y += DY
            elif k == 'r':
                self._aktivasi('r', st[1], st[2], self.y)
                a, b = self._ujung(st[1], st[2])
                self.edge(st[3], 'html=1;endArrow=open;endFill=0;dashed=1;verticalAlign=bottom;fontSize=15;labelBackgroundColor=#ffffff;' + FONT,
                          (a, self.y), (b, self.y))
                self.y += DY
            elif k == 's':
                if st[2].startswith('kirimPengingatJatuhTempo'):  # dipicu penjadwal: aktivasi baru
                    self.tumpuk = []
                self.penanda(st)
                self.num += 1
                self._aktivasi('m', st[1], st[1], self.y)
                x = self.xs[st[1]] + AW
                self.edge(f'{self.num}: {st[2]}',
                          'html=1;endArrow=block;endFill=1;align=left;verticalAlign=middle;fontSize=15;'
                          'labelPosition=right;spacingLeft=4;labelBackgroundColor=#ffffff;' + FONT,
                          (x, self.y), (x, self.y + 18), pts=[(x + 35, self.y), (x + 35, self.y + 18)])
                self.y += DY + 12
            else:
                self.fragment(st, depth)

    def fragment(self, st, depth):
        kind = st[0]
        operands = st[1] if kind == 'alt' else [(st[1], st[2])]
        ids = set()
        for _, sub in operands:
            ids |= self.involved(sub)
        xs = [self.xs[i] for i in ids]
        pad = 55 - depth * 10
        x1 = min(xs) - pad
        # self-message: frame dilebarkan sampai menutup labelnya bila lifeline-nya paling kanan
        lebar_self = [len(st[2]) * 8 + 70 for _, sub in operands for st in self.semua_self(sub)
                      if self.xs[st[1]] == max(xs)]
        x2 = max(xs) + max([pad + (40 if any(self.ada_self(sub) for _, sub in operands) else 0)] + lebar_self)
        # label pesan yang panjang tidak boleh keluar dari bingkai
        def kanan(steps):
            hasil = 0
            for st in steps:
                if st[0] == 'm':
                    tengah = (self.xs[st[1]] + self.xs[st[2]]) / 2
                    hasil = max(hasil, tengah + len(st[3]) * 3.8 + 30)
                elif st[0] == 's':
                    hasil = max(hasil, self.xs[st[1]] + len(st[2]) * 7.4 + 75)
                elif st[0] == 'alt':
                    hasil = max([hasil] + [kanan(sub) for _, sub in st[1]])
                else:
                    hasil = max(hasil, kanan(st[2]))
            return hasil

        x2 = max([x2] + [kanan(sub) for _, sub in operands])
        y_top = self.y - 14
        self.y = y_top + 22
        seps = []
        awal = list(self.tumpuk)   # setiap cabang berangkat dari keadaan aktif yang sama
        akhir = []                 # bar yang dibuka tiap cabang
        for i, (guard, sub) in enumerate(operands):
            akhir.append([b for b in self.tumpuk if b not in awal] if i else [])
            self.tumpuk = list(awal)
            if i > 0:
                self.y += 4
                seps.append(self.y)
            self.vertex(guard, 'text;html=1;align=left;verticalAlign=top;fontSize=15;fontStyle=2;labelBackgroundColor=#ffffff;' + FONT,
                        x1 + 6, self.y + 2, 420, 22)
            self.y += 46
            luar = self.eks
            m = re.match(r'\[(\d+a):', guard)
            if m:
                self.eks = m.group(1)
            self.run(sub, depth + 1)
            self.eks = luar
        # controller yang aktif di lebih dari satu cabang memakai satu bar yang menerus
        for idx, b in enumerate(list(self.tumpuk)):
            if b in awal or self.jenis[b[0]] != 'control':
                continue
            lama = next((x for cabang in akhir[1:] for x in cabang if x[0] == b[0]), None)
            if lama:
                lama[2] = max(lama[2], b[2])
                self.bar.remove(b)
                self.tumpuk[idx] = lama
        y_bot = self.y
        self.y += 26
        self.cells.insert(0,
            f'<mxCell id="{self._id()}" value="{kind}" style="shape=umlFrame;whiteSpace=wrap;html=1;'
            f'width=50;height=22;fontSize=15;fontStyle=1;boundedLbl=1;verticalAlign=middle;align=center;'
            f'fillColor=none;{FONT}" vertex="1" parent="1"><mxGeometry x="{x1}" y="{y_top}" '
            f'width="{x2 - x1}" height="{y_bot - y_top}" as="geometry"/></mxCell>')
        for sy in seps:
            self.edge('', 'html=1;endArrow=none;dashed=1;dashPattern=8 4;', (x1, sy), (x2, sy))

    # ------------------------------------------------------------ keluaran
    def render(self, steps):
        self.run(steps)
        bottom = self.y + 20
        batas = len(self.cells)       # sel sesudah ini (kepala, lifeline, bar) digambar paling bawah
        heads = []
        for pid, label, kind in self.parts:
            x = self.xs[pid]
            if kind == 'external':
                st = 'rounded=0;whiteSpace=wrap;html=1;dashed=1;'
                w, h = 150, 50
                st += 'fontSize=15;' + FONT
                self.vertex(label, st, x - w / 2, TOP + HEAD_H - h, w, h)
                heads.append(x)
                continue
            if kind == 'actor':
                st = 'shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;'
                w, h = 30, 50
            else:
                shape = {'boundary': 'shape=umlBoundary;', 'control': 'ellipse;shape=umlControl;',
                         'entity': 'ellipse;shape=umlEntity;'}[kind]
                st = shape + 'verticalLabelPosition=bottom;verticalAlign=top;html=1;whiteSpace=wrap;'
                w, h = (50, 40) if kind == 'boundary' else (40, 40)
            st += 'fontSize=15;' + FONT
            self.vertex(label, st, x - w / 2, TOP, w, h)
            heads.append(x)
        for x in heads:
            self.edge('', 'html=1;endArrow=none;dashed=1;strokeColor=#808080;', (x, TOP + HEAD_H), (x, bottom))
        for pid, y0, y1 in self.bar:
            self.vertex('', 'rounded=0;html=1;fillColor=#ffffff;strokeColor=#000000;',
                        self.xs[pid] - AW, y0, 2 * AW, y1 - y0)
        width = max(heads) + 260
        self.vertex(self.title, 'text;html=1;align=left;fontSize=17;fontStyle=1;' + FONT, 10, 5, 700, 24)
        body = ''.join(self.cells[batas:] + self.cells[:batas])   # label pesan di atas bar
        return (f'<mxfile host="drawio"><diagram name="{html.escape(self.title)}" id="sd">'
                f'<mxGraphModel grid="0" page="1" pageWidth="{int(width)}" pageHeight="{int(bottom + 20)}">'
                f'<root><mxCell id="0"/><mxCell id="1" parent="0"/>{body}</root></mxGraphModel></diagram></mxfile>')


def buat(path_drawio, title, parts, steps, export=True):
    s = Seq(title, parts)
    xml = s.render(steps)
    with open(path_drawio, 'w', encoding='utf-8') as f:
        f.write(xml)
    png = os.path.splitext(path_drawio)[0] + '.png'
    if export:
        subprocess.run([DRAWIO, '-x', '-f', 'png', '-s', '2', '-b', '10', '-o', png, path_drawio],
                       check=True, capture_output=True)
    return png
