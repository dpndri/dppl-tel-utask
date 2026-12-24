"""Generator rancangan antarmuka Tel-UTask (P01-P17) untuk DPPL subbab 3.1.

Setiap layar ditulis sebagai HTML seukuran ponsel (360 x 760 dp), lalu dirender ke PNG
dengan Microsoft Edge headless (skala 2x).

Pemakaian:  python build_ui.py            -> html/ dan png/
            python build_ui.py --no-png   -> hanya html/

Label objek mengikuti tabel objek UI pada dppl-build/data_uc.py.
Data mata kuliah, tugas, dan nama mahasiswa hanyalah contoh ilustrasi.
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
HTML_DIR = os.path.join(ROOT, 'html')
PNG_DIR = os.path.join(ROOT, 'png')
EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
W, H = 360, 760

# ------------------------------------------------------------------ ikon (Material Icons, Apache 2.0)
ICON = {
    'home': 'M10 20v-6h4v6h5v-8h3L12 3 2 12h3v8z',
    'list': 'M3 13h2v-2H3v2zm0 4h2v-2H3v2zm0-8h2V7H3v2zm4 4h14v-2H7v2zm0 4h14v-2H7v2zM7 7v2h14V7H7z',
    'event': 'M19 4h-1V2h-2v2H8V2H6v2H5c-1.11 0-1.99.9-1.99 2L3 20a2 2 0 002 2h14c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 '
             '16H5V10h14v10zM9 14H7v-2h2v2zm4 0h-2v-2h2v2zm4 0h-2v-2h2v2z',
    'chart': 'M5 9.2h3V19H5zM10.6 5h2.8v14h-2.8zm5.6 8H19v6h-2.8z',
    'person': 'M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z',
    'filter': 'M10 18h4v-2h-4v2zM3 6v2h18V6H3zm3 7h12v-2H6v2z',
    'back': 'M20 11H7.83l5.59-5.59L12 4l-8 8 8 8 1.41-1.41L7.83 13H20v-2z',
    'add': 'M19 13h-6v6h-2v-6H5v-2h6V5h2v6h6v2z',
    'bell': 'M12 22c1.1 0 2-.9 2-2h-4c0 1.1.89 2 2 2zm6-6v-5c0-3.07-1.64-5.64-4.5-6.32V4c0-.83-.67-1.5-1.5-1.5s-1.5.67'
            '-1.5 1.5v.68C7.63 5.36 6 7.92 6 11v5l-2 2v1h16v-1l-2-2z',
    'sync': 'M12 4V1L8 5l4 4V6c3.31 0 6 2.69 6 6 0 1.01-.25 1.97-.7 2.8l1.46 1.46A7.93 7.93 0 0020 12c0-4.42-3.58-8-8-8zm0 '
            '14c-3.31 0-6-2.69-6-6 0-1.01.25-1.97.7-2.8L5.24 7.74A7.93 7.93 0 004 12c0 4.42 3.58 8 8 8v3l4-4-4-4v3z',
    'lock': 'M18 8h-1V6c0-2.76-2.24-5-5-5S7 3.24 7 6v2H6c-1.1 0-2 .9-2 2v10c0 1.1.9 2 2 2h12c1.1 0 2-.9 2-2V10c0-1.1-.9-2'
            '-2-2zm-6 9c-1.1 0-2-.9-2-2s.9-2 2-2 2 .9 2 2-.9 2-2 2zm3.1-9H8.9V6c0-1.71 1.39-3.1 3.1-3.1 1.71 0 3.1 1.39 '
            '3.1 3.1v2z',
    'more': 'M12 8c1.1 0 2-.9 2-2s-.9-2-2-2-2 .9-2 2 .9 2 2 2zm0 2c-1.1 0-2 .9-2 2s.9 2 2 2 2-.9 2-2-.9-2-2-2zm0 6c-1.1 '
            '0-2 .9-2 2s.9 2 2 2 2-.9 2-2-.9-2-2-2z',
    'check': 'M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41z',
    'drag': 'M20 9H4v2h16V9zM4 15h16v-2H4v2z',
    'left': 'M15.41 7.41L14 6l-6 6 6 6 1.41-1.41L10.83 12z',
    'right': 'M10 6L8.59 7.41 13.17 12l-4.58 4.59L10 18l6-6z',
    'close': 'M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.59 17.59 19 19 17.59 13.59 12z',
    'group': 'M16 11c1.66 0 2.99-1.34 2.99-3S17.66 5 16 5c-1.66 0-3 1.34-3 3s1.34 3 3 3zm-8 0c1.66 0 2.99-1.34 2.99-3S9.66 '
             '5 8 5C6.34 5 5 6.34 5 8s1.34 3 3 3zm0 2c-2.33 0-7 1.17-7 3.5V19h14v-2.5c0-2.33-4.67-3.5-7-3.5zm8 0c-.29 '
             '0-.62.02-.97.05 1.16.84 1.97 1.97 1.97 3.45V19h6v-2.5c0-2.33-4.67-3.5-7-3.5z',
    'edit': 'M3 17.25V21h3.75L17.81 9.94l-3.75-3.75L3 17.25zM20.71 7.04a1 1 0 000-1.41l-2.34-2.34a1 1 0 00-1.41 0l-1.83 '
            '1.83 3.75 3.75 1.83-1.83z',
    'down': 'M7 10l5 5 5-5z',
    'clock': 'M11.99 2C6.47 2 2 6.48 2 12s4.47 10 9.99 10C17.52 22 22 17.52 22 12S17.52 2 11.99 2zM12 20c-4.42 0-8-3.58-8'
             '-8s3.58-8 8-8 8 3.58 8 8-3.58 8-8 8zm.5-13H11v6l5.25 3.15.75-1.23-4.5-2.67z',
    'star': 'M12 17.27L18.18 21l-1.64-7.03L22 9.24l-7.19-.61L12 2 9.19 8.63 2 9.24l5.46 4.73L5.82 21z',
    'info': 'M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm1 15h-2v-6h2v6zm0-8h-2V7h2v2z',
    'school': 'M5 13.18v4L12 21l7-3.82v-4L12 17l-7-3.82zM12 3L1 9l11 6 9-4.91V17h2V9L12 3z',
}


def ic(name, size=24, color='currentColor', cls=''):
    return (f'<svg class="ic {cls}" width="{size}" height="{size}" viewBox="0 0 24 24" fill="{color}">'
            f'<path d="{ICON[name]}"/></svg>')


CSS = """
@font-face{font-family:Roboto;font-weight:400;src:url(../fonts/Roboto-Regular.ttf)}
@font-face{font-family:Roboto;font-weight:500;src:url(../fonts/Roboto-Medium.ttf)}
@font-face{font-family:Roboto;font-weight:700;src:url(../fonts/Roboto-Bold.ttf)}
:root{--p:#C4161C;--pd:#9E1116;--pl:#FCEBEC;--bg:#F5F5F6;--tx:#1C1B1F;--tx2:#5E5E66;--tx3:#8A8A92;
 --line:#E3E3E6;--hi:#D32F2F;--hib:#FDECEC;--md:#EF6C00;--mdb:#FFF1E2;--lo:#2E7D32;--lob:#E8F5E9;--ok:#2E7D32}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:360px;height:760px;overflow:hidden}
body{font-family:Roboto,sans-serif;color:var(--tx);background:var(--bg);font-size:14px;line-height:1.35;position:relative}
.ic{display:inline-block;vertical-align:middle;flex:none}
.sb{height:24px;display:flex;align-items:center;justify-content:space-between;padding:0 14px;font-size:12px;
 font-weight:500;background:var(--pd);color:#fff}
.sb.light{background:transparent;color:var(--tx)}
.sb .r{display:flex;gap:5px;align-items:center}
.bat{width:18px;height:9px;border:1.5px solid currentColor;border-radius:2px;position:relative}
.bat:after{content:'';position:absolute;left:1px;top:1px;width:11px;height:4px;background:currentColor}
.sig{width:12px;height:10px;background:linear-gradient(to top right,currentColor 50%,transparent 50%)}
.ab{height:56px;background:var(--p);color:#fff;display:flex;align-items:center;padding:0 8px 0 16px;gap:12px}
.ab .t{font-size:19px;font-weight:500;flex:1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ab.back{padding-left:8px}
.ib{width:40px;height:40px;display:flex;align-items:center;justify-content:center;border-radius:50%}
.content{position:absolute;top:80px;left:0;right:0;bottom:64px;overflow:hidden;padding:12px}
.content.nonav{bottom:0}
.nav{position:absolute;left:0;right:0;bottom:0;height:64px;background:#fff;border-top:1px solid var(--line);
 display:flex}
.nav div{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:11px;
 color:var(--tx3);gap:2px}
.nav div.on{color:var(--p);font-weight:500}
.nav div.on .pill{background:var(--pl)}
.pill{width:52px;height:28px;border-radius:14px;display:flex;align-items:center;justify-content:center}
.card{background:#fff;border-radius:12px;padding:12px;box-shadow:0 1px 2px rgba(0,0,0,.08);margin-bottom:10px}
.h{font-size:15px;font-weight:500;margin-bottom:6px;display:flex;align-items:center;justify-content:space-between}
.sub{color:var(--tx2);font-size:12.5px}
.small{font-size:11.5px;color:var(--tx3)}
.row{display:flex;align-items:center;gap:8px}
.sp{flex:1}
.chip{display:inline-flex;align-items:center;height:20px;padding:0 8px;border-radius:10px;font-size:11px;font-weight:500;
 white-space:nowrap}
.c-hi{background:var(--hib);color:var(--hi)}.c-md{background:var(--mdb);color:var(--md)}.c-lo{background:var(--lob);color:var(--lo)}
.c-gr{background:#EEEEF0;color:var(--tx2)}.c-bl{background:#E7F0FB;color:#1C5FA8}.c-rd{background:var(--pl);color:var(--pd)}
.btn{height:40px;border-radius:20px;background:var(--p);color:#fff;font-weight:500;font-size:14px;display:flex;
 align-items:center;justify-content:center;gap:6px;padding:0 18px}
.btn.o{background:#fff;color:var(--p);border:1px solid #D9A3A5}
.btn.t{background:transparent;color:var(--p);padding:0 10px}
.btn.g{background:#EEEEF0;color:var(--tx)}
.bar{height:6px;border-radius:3px;background:#ECECEE;overflow:hidden}
.bar i{display:block;height:100%;background:var(--p);border-radius:3px}
.bar.g i{background:var(--ok)}
.item{background:#fff;border-radius:12px;padding:10px 10px 10px 12px;margin-bottom:8px;
 box-shadow:0 1px 2px rgba(0,0,0,.08);display:flex;gap:10px}
.item .stripe{width:4px;border-radius:2px;flex:none}
.item .t{font-weight:500;font-size:14px}
.chips{display:flex;gap:5px;flex-wrap:wrap;margin-top:5px}
.field{border:1px solid #BDBDC2;border-radius:6px;height:46px;padding:0 12px;display:flex;align-items:center;
 position:relative;margin-bottom:14px;background:#fff;font-size:14px}
.field .lb{position:absolute;top:-8px;left:9px;background:#fff;padding:0 4px;font-size:11.5px;color:var(--tx2)}
.field.ro{background:#F3F3F5;color:var(--tx2)}
.field.ta{height:62px;align-items:flex-start;padding-top:12px}
.seg{display:flex;border:1px solid #BDBDC2;border-radius:20px;overflow:hidden;height:34px;margin-bottom:14px}
.seg div{flex:1;display:flex;align-items:center;justify-content:center;font-size:12.5px;border-right:1px solid #BDBDC2;gap:4px}
.seg div:last-child{border-right:none}
.lbl{font-size:12px;color:var(--tx2);margin:0 0 6px 2px}
.tabs{display:flex;background:#fff;border-bottom:1px solid var(--line)}
.tabs div{flex:1;text-align:center;padding:11px 0 9px;font-size:13.5px;color:var(--tx2);font-weight:500}
.tabs div.on{color:var(--p);border-bottom:3px solid var(--p)}
.fab{position:absolute;right:16px;bottom:80px;height:52px;border-radius:16px;background:var(--p);color:#fff;
 display:flex;align-items:center;gap:6px;padding:0 18px 0 14px;font-weight:500;box-shadow:0 3px 8px rgba(0,0,0,.25)}
.scrim{position:absolute;inset:0;background:rgba(0,0,0,.45)}
.sheet{position:absolute;left:0;right:0;bottom:0;background:#fff;border-radius:20px 20px 0 0;padding:10px 18px 18px}
.grab{width:36px;height:4px;border-radius:2px;background:#C9C9CE;margin:0 auto 12px}
.chk{width:20px;height:20px;border-radius:4px;border:2px solid #8A8A92;display:flex;align-items:center;
 justify-content:center;flex:none}
.chk.on{background:var(--p);border-color:var(--p)}
.sw{width:44px;height:24px;border-radius:12px;background:var(--p);position:relative;flex:none}
.sw:after{content:'';position:absolute;right:3px;top:3px;width:18px;height:18px;border-radius:50%;background:#fff}
.dd{display:flex;align-items:center;justify-content:space-between;border:1px solid #BDBDC2;border-radius:6px;
 height:32px;padding:0 6px 0 10px;font-size:12.5px;background:#fff}
.sec{font-size:13px;font-weight:500;color:var(--tx2);margin:12px 2px 8px}
.logo{width:92px;height:92px;border-radius:26px;background:var(--p);display:flex;align-items:center;
 justify-content:center;box-shadow:0 6px 18px rgba(196,22,28,.35)}
"""


def statusbar(time='09.41', light=False):
    return (f'<div class="sb{" light" if light else ""}"><span>{time}</span><span class="r"><span class="sig"></span>'
            f'<span style="font-size:10px">4G</span><span class="bat"></span></span></div>')


def appbar(title, back=False, actions=''):
    lead = f'<span class="ib">{ic("back")}</span>' if back else ''
    return f'<div class="ab{" back" if back else ""}">{lead}<span class="t">{title}</span>{actions}</div>'


NAVS = [('home', 'Beranda'), ('list', 'Tugas'), ('event', 'Kalender'), ('chart', 'Analitik'), ('person', 'Profil')]


def nav(active):
    items = ''.join(f'<div class="{"on" if l == active else ""}"><span class="pill">{ic(i, 22)}</span>{l}</div>'
                    for i, l in NAVS)
    return f'<div class="nav">{items}</div>'


PRIO = {'Tinggi': ('c-hi', 'var(--hi)'), 'Sedang': ('c-md', 'var(--md)'), 'Rendah': ('c-lo', 'var(--lo)')}


def chip(text, cls='c-gr'):
    return f'<span class="chip {cls}">{text}</span>'


def prio(p):
    return chip(p, PRIO[p][0])


def bar(pct, green=False, h=6):
    return f'<div class="bar{" g" if green else ""}" style="height:{h}px"><i style="width:{pct}%"></i></div>'


def page(body, title):
    return (f'<!DOCTYPE html><html lang="id"><head><meta charset="utf-8"><title>{title}</title>'
            f'<style>{CSS}</style></head><body>{body}</body></html>')


# ------------------------------------------------------------------ data contoh (konsisten antarlayar)
TUGAS = [  # judul, mk, tenggat, prioritas, kategori, status, sumber
    ('Tugas Besar DPPL', 'Rekayasa Perangkat Lunak', 'Rab, 16 Des 2026 · 23.59', 'Tinggi', 'Tugas Besar',
     'Sedang Dikerjakan', 'CeLOE'),
    ('Laporan Praktikum Modul 6', 'Pemrograman Perangkat Bergerak', 'Sel, 15 Des 2026 · 21.00', 'Tinggi', 'Praktikum',
     'Belum Dikerjakan', 'Non-CeLOE'),
    ('Kuis Normalisasi', 'Basis Data', 'Kam, 17 Des 2026 · 08.00', 'Sedang', 'Individu', 'Belum Dikerjakan', 'CeLOE'),
    ('Resume Bab Pencarian Heuristik', 'Kecerdasan Buatan', 'Jum, 18 Des 2026 · 23.59', 'Rendah', 'Individu',
     'Belum Dikerjakan', 'CeLOE'),
    ('Konfigurasi VLAN', 'Jaringan Komputer', 'Sab, 12 Des 2026 · 23.59', 'Sedang', 'Praktikum', 'Selesai', 'Non-CeLOE'),
]
MK = [('IF3201', 'Rekayasa Perangkat Lunak', 4, '4 – Sulit'), ('IF3102', 'Basis Data', 3, '3 – Sedang'),
      ('IF3210', 'Pemrograman Perangkat Bergerak', 3, '3 – Sedang'), ('IF3305', 'Kecerdasan Buatan', 3, '4 – Sulit'),
      ('IF3401', 'Jaringan Komputer', 3, '3 – Sedang')]
ANGGOTA = [('Andi Pratama', '1301223001', 'Ketua', 50), ('Budi Santoso', '1301223014', 'Anggota', 50),
           ('Citra Lestari', '1301223027', 'Anggota', 100), ('Dewi Anggraini', '1301223042', 'Anggota', 0)]
SUBTUGAS = [('Bab 1 Pendahuluan', 'Andi Pratama', True), ('Bab 2 Perancangan Global', 'Budi Santoso', True),
            ('Realisasi Use Case #1–#6', 'Citra Lestari', True), ('Realisasi Use Case #7–#12', 'Dewi Anggraini', False),
            ('Diagram Kelas dan Detil Kelas', 'Budi Santoso', False), ('Matriks Kerunutan', 'Andi Pratama', False)]
STATUS_CHIP = {'Belum Dikerjakan': 'c-gr', 'Sedang Dikerjakan': 'c-bl', 'Selesai': 'c-lo'}


def task_item(t, menu=False):
    judul, mk, tg, p, kat, st, src = t
    more = f'<span style="color:var(--tx3)">{ic("more", 20)}</span>' if menu else ''
    return (f'<div class="item"><span class="stripe" style="background:{PRIO[p][1]}"></span><div style="flex:1;min-width:0">'
            f'<div class="row"><span class="t" style="flex:1">{judul}</span>{more}</div>'
            f'<div class="sub">{mk}</div><div class="small row" style="margin-top:3px">{ic("clock", 14, "#8A8A92")} {tg}</div>'
            f'<div class="chips">{prio(p)}{chip(kat)}{chip(st, STATUS_CHIP[st])}{chip(src, "c-rd" if src == "CeLOE" else "c-gr")}'
            f'</div></div></div>')


# ------------------------------------------------------------------ layar
def p01():
    b = statusbar(light=True) + f"""
<div style="position:absolute;top:24px;left:0;right:0;bottom:0;background:linear-gradient(180deg,#fff 0%,#fff 55%,#FBEDEE 100%);
 display:flex;flex-direction:column;align-items:center;padding:96px 28px 0">
 <div class="logo">{ic('check', 58, '#fff')}</div>
 <div style="font-size:30px;font-weight:700;margin-top:20px;color:var(--p)">Tel-UTask</div>
 <div class="sub" style="margin-top:4px;text-align:center">Manajemen tugas akademik dan prioritas deadline</div>
 <div class="card" style="margin-top:44px;width:100%;padding:14px">
  <div class="row" style="align-items:flex-start;gap:10px">{ic('info', 20, '#5E5E66')}
   <span style="font-size:13px">Tel-UTask akan membaca profil akademik, KRS, dan tugas CeLOE Anda.</span></div>
  <div class="row" style="align-items:flex-start;gap:10px;margin-top:10px">{ic('lock', 20, '#2E7D32')}
   <span style="font-size:13px">Password SSO tidak disimpan oleh aplikasi.</span></div>
 </div>
 <div class="btn" style="width:100%;height:48px;border-radius:24px;margin-top:22px;font-size:15px">{ic('school', 20, '#fff')}
  Login dengan SSO</div>
 <div class="small" style="position:absolute;bottom:24px">Universitas Telkom · Prodi S1 Informatika</div>
</div>"""
    return b


def p02():
    b = statusbar(light=True) + f"""
<div style="height:56px;background:#fff;border-bottom:1px solid var(--line);display:flex;align-items:center;padding:0 6px;gap:6px">
 <span class="ib">{ic('close')}</span>
 <div style="flex:1;min-width:0"><div style="font-size:14px;font-weight:500">Login SSO</div>
  <div class="small row" style="gap:3px;color:var(--ok)">{ic('lock', 13, '#2E7D32')}<span style="color:var(--tx2)">https:// · halaman SSO resmi Telkom University</span></div></div>
 <span class="btn t">Batal</span>
</div>
<div style="position:absolute;top:80px;left:0;right:0;bottom:0;background:#EEF1F5;padding:40px 22px">
 <div style="background:#fff;border-radius:8px;padding:24px 20px;box-shadow:0 2px 8px rgba(0,0,0,.1)">
  <div style="text-align:center;font-size:17px;font-weight:700;color:#333">Single Sign-On</div>
  <div style="text-align:center;font-size:12px;color:#777;margin:2px 0 20px">Telkom University</div>
  <div class="field" style="border-radius:4px"><span class="lb">Username</span><span>andipratama</span></div>
  <div class="field" style="border-radius:4px;border-color:#D32F2F"><span class="lb" style="color:#D32F2F">Password</span>
   <span style="letter-spacing:3px">••••••••</span></div>
  <div style="color:#D32F2F;font-size:12.5px;margin:-6px 0 14px">Kredensial salah</div>
  <div style="height:42px;border-radius:4px;background:#3A4A5E;color:#fff;display:flex;align-items:center;
   justify-content:center;font-weight:500">Masuk</div>
 </div>
 <div class="small" style="text-align:center;margin-top:16px;padding:0 10px">Konten di atas dimuat langsung dari layanan SSO
  di dalam web view. Isian username dan password tidak dibaca aplikasi Tel-UTask.</div>
</div>"""
    return b


def p03():
    rek = ''.join(f'<div class="row" style="padding:6px 0;border-top:{"none" if i == 0 else "1px solid var(--line)"}">'
                  f'<span style="width:22px;height:22px;border-radius:11px;background:var(--pl);color:var(--p);font-weight:700;'
                  f'font-size:12px;display:flex;align-items:center;justify-content:center">{i + 1}</span>'
                  f'<span style="flex:1;font-size:13px">{j}</span><span class="small">P = {s}</span></div>'
                  for i, (j, s) in enumerate([('Tugas Besar DPPL', '4,0'), ('Laporan Praktikum Modul 6', '3,5'),
                                              ('Kuis Normalisasi', '3,5')]))
    dekat = ''.join(f'<div class="row" style="padding:7px 0;border-top:{"none" if i == 0 else "1px solid var(--line)"}">'
                    f'<span style="width:4px;height:30px;border-radius:2px;background:{PRIO[t[3]][1]}"></span>'
                    f'<div style="flex:1"><div style="font-size:13.5px;font-weight:500">{t[0]}</div>'
                    f'<div class="small">{t[2]}</div></div>{prio(t[3])}</div>'
                    for i, t in enumerate([TUGAS[1], TUGAS[0], TUGAS[2]]))
    b = statusbar() + appbar('Beranda', actions=f'<span class="ib">{ic("bell")}</span>') + f"""
<div class="content">
 <div style="font-size:20px;font-weight:500;margin:2px 2px 10px">Halo, Andi Pratama</div>
 <div class="card row" style="padding:10px 12px">{ic('sync', 20, '#2E7D32')}
  <div style="flex:1"><div style="font-size:13px;font-weight:500">Status sinkronisasi</div>
  <div class="small">CeLOE: 14 Des 2026 08.12 · KRS: 10 Des 2026 19.30</div></div>{chip('Tersinkron', 'c-lo')}</div>
 <div class="row" style="gap:10px;align-items:stretch">
  <div class="card" style="flex:1;margin-bottom:10px"><div class="sub">Tugas aktif</div>
   <div style="font-size:26px;font-weight:700;color:var(--p)">4</div><div class="small">belum Selesai</div></div>
  <div class="card" style="flex:1;margin-bottom:10px"><div class="sub">Tepat waktu: 85%</div>
   <div style="margin:12px 0 6px">{bar(85, True, 8)}</div><div class="small">11 dari 13 tugas</div></div>
 </div>
 <div class="card"><div class="h">Tenggat terdekat</div>{dekat}</div>
 <div class="card"><div class="h">Rekomendasi hari ini {ic('star', 18, '#EF6C00')}</div>{rek}
  <div class="btn o" style="margin-top:8px;height:36px">Rekomendasi Prioritas</div></div>
</div>""" + nav('Beranda')
    return b


def p04():
    mk = ''.join(f'<div style="padding:8px 0;border-top:{"none" if i == 0 else "1px solid var(--line)"}">'
                 f'<div class="row"><div style="flex:1"><div style="font-size:13.5px;font-weight:500">{n}</div>'
                 f'<div class="small">{k} · {s} SKS</div></div>'
                 f'<div style="width:118px"><div class="small" style="margin-bottom:2px">Tingkat kesulitan</div>'
                 f'<div class="dd"><span>{d}</span>{ic("down", 18)}</div></div></div></div>'
                 for i, (k, n, s, d) in enumerate(MK))
    b = statusbar() + appbar('Profil Akademik / KRS') + f"""
<div class="content">
 <div class="card row" style="gap:12px">
  <div style="width:52px;height:52px;border-radius:26px;background:var(--pl);display:flex;align-items:center;
   justify-content:center">{ic('person', 30, '#C4161C')}</div>
  <div style="flex:1"><div style="font-size:16px;font-weight:500">Andi Pratama</div><div class="sub">NIM 1301223001</div>
   <div class="sub">S1 Informatika · Angkatan 2022</div></div></div>
 <div class="card row" style="padding:10px 12px"><div style="flex:1"><div style="font-size:13px;font-weight:500">
  Semester Ganjil 2026/2027</div><div class="small">Sinkron terakhir 10 Des 2026 19.30 · 16 SKS</div></div>
  <div class="btn o" style="height:34px;padding:0 12px;font-size:13px">{ic('sync', 18)} Sinkronkan KRS</div></div>
 <div class="card"><div class="h">Mata kuliah aktif</div>{mk}</div>
 <div class="btn t" style="justify-content:flex-start">Keluar</div>
</div>""" + nav('Profil')
    return b


def p05_body():
    items = ''.join(task_item(t, menu=t[6] == 'Non-CeLOE') for t in [TUGAS[1], TUGAS[0], TUGAS[2], TUGAS[3]])
    return (statusbar() + appbar('Tugas', actions=f'<span class="ib">{ic("filter")}</span>') + f"""
<div style="position:absolute;top:80px;left:0;right:0"><div class="tabs"><div class="on">Semua</div><div>CeLOE</div>
 <div>Non-CeLOE</div></div></div>
<div class="content" style="top:126px">
 <div class="card row" style="padding:8px 10px;margin-bottom:10px">{ic('sync', 20, '#C4161C')}
  <div style="flex:1;font-size:13px">Terakhir sinkron 14 Des 2026 08.12</div>
  <div class="btn" style="height:32px;padding:0 12px;font-size:12.5px">Sinkronisasi Tugas CeLOE</div></div>
 {items}
</div>
<div class="fab">{ic('add', 22, '#fff')} Tugas Non-CeLOE</div>""" + nav('Tugas'))


def p05():
    return p05_body()


def p06():
    b = statusbar() + appbar('Tambah Tugas Non-CeLOE', back=True) + f"""
<div class="content nonav" style="background:#fff;padding:18px 16px">
 <div class="field"><span class="lb">Judul tugas *</span>Laporan Praktikum Modul 6</div>
 <div class="field"><span class="lb">Mata kuliah *</span><span style="flex:1">Pemrograman Perangkat Bergerak</span>{ic('down')}</div>
 <div class="field"><span class="lb">Tenggat *</span><span style="flex:1">Sel, 15 Des 2026 · 21.00</span>{ic('event', 20, '#5E5E66')}</div>
 <div class="field ta"><span class="lb">Deskripsi</span><span class="sub">Unggah PDF laporan modul 6 beserta kode program.</span></div>
 <div class="lbl">Kategori</div>
 <div class="seg"><div>Individu</div><div style="background:var(--pl);color:var(--pd);font-weight:500">{ic('check', 16)}Praktikum</div>
  <div>Tugas Besar</div></div>
 <div class="lbl">Prioritas</div>
 <div class="seg"><div style="background:var(--hib);color:var(--hi);font-weight:500">{ic('check', 16)}Tinggi</div>
  <div style="color:var(--md)">Sedang</div><div style="color:var(--lo)">Rendah</div></div>
 <div class="row" style="margin-bottom:12px"><span class="lbl" style="margin:0">Status</span><span class="sp"></span>
  {chip('Belum Dikerjakan', 'c-gr')}</div>
 <div class="btn g" style="height:38px;justify-content:flex-start;color:var(--tx3)">{ic('list', 20, '#8A8A92')}
  Sub-tugas <span class="small">(tersedia setelah tugas disimpan)</span></div>
 <div class="row" style="position:absolute;left:16px;right:16px;bottom:18px;gap:10px">
  <div class="btn o" style="flex:1">Batal</div><div class="btn" style="flex:1">Simpan</div></div>
</div>"""
    return b


def p07_body():
    t = TUGAS[0]
    return statusbar() + appbar('Detail Tugas', back=True,
                                actions=f'<span class="ib">{ic("edit", 22)}</span>') + f"""
<div class="content nonav">
 <div class="card">
  <div style="font-size:19px;font-weight:500">{t[0]}</div>
  <div class="sub" style="margin-top:2px">{t[1]}</div>
  <div class="row" style="margin-top:8px;gap:6px">{ic('clock', 18, '#C4161C')}
   <span style="font-size:13.5px">{t[2]}</span><span class="sp"></span>{chip('2 hari lagi', 'c-rd')}</div>
  <div class="chips" style="margin-top:10px">{prio(t[3])}{chip(t[4])}{chip(t[6], 'c-rd')}</div>
 </div>
 <div class="card"><div class="lbl">Status</div>
  <div class="dd" style="height:42px;font-size:14px">{chip('Sedang Dikerjakan', 'c-bl')}{ic('down')}</div></div>
 <div class="card"><div class="h">Progres sub-tugas <span style="color:var(--p)">50% selesai</span></div>
  {bar(50, h=8)}<div class="small" style="margin-top:6px">3 dari 6 sub-tugas selesai</div>
  <div class="btn o" style="margin-top:10px;height:36px">{ic('list', 18)} Lihat Sub-tugas</div></div>
 <div class="row" style="gap:10px">
  <div class="btn o" style="flex:1">{ic('bell', 18)} Pengingat</div>
  <div class="btn o" style="flex:1">{ic('edit', 18)} Ubah</div></div>
 <div class="btn" style="margin-top:10px">{ic('group', 20, '#fff')} Koordinasi Kelompok</div>
</div>"""


def p07():
    return p07_body()


def p08():
    rows = ''.join(f'<div class="row" style="padding:9px 0;border-top:{"none" if i == 0 else "1px solid var(--line)"}">'
                   f'<span class="chk{" on" if d else ""}">{ic("check", 16, "#fff") if d else ""}</span>'
                   f'<div style="flex:1"><div style="font-size:13.5px;{"text-decoration:line-through;color:#8A8A92" if d else ""}">{j}</div>'
                   f'<div class="small">{a}</div></div><span style="color:var(--tx3)">{ic("more", 20)}</span></div>'
                   for i, (j, a, d) in enumerate(SUBTUGAS))
    b = statusbar() + appbar('Sub-tugas', back=True) + f"""
<div class="content nonav">
 <div class="card"><div style="font-size:15px;font-weight:500">Tugas Besar DPPL</div>
  <div class="row" style="margin:8px 0 4px"><span class="sub" style="flex:1">50% selesai</span><span class="small">3/6</span></div>
  {bar(50, h=8)}</div>
 <div class="card">{rows}</div>
 <div class="card row" style="padding:6px 6px 6px 12px">
  <span class="small" style="flex:1;font-size:13.5px">Tambah sub-tugas</span>
  <span style="width:38px;height:38px;border-radius:19px;background:var(--p);display:flex;align-items:center;
   justify-content:center">{ic('add', 22, '#fff')}</span></div>
 <div style="color:var(--hi);font-size:12px;margin:-4px 4px 0">Judul sub-tugas wajib diisi</div>
</div>"""
    return b


def p09():
    jad = [('H-3 hari', 'Min, 13 Des 2026 · 23.59', 'terlewat, tidak dijadwalkan'),
           ('H-1 hari', 'Sel, 15 Des 2026 · 23.59', 'terjadwal'), ('H-3 jam', 'Rab, 16 Des 2026 · 20.59', 'terjadwal')]
    rows = ''.join(f'<div class="row" style="padding:8px 0;border-top:1px solid var(--line)">{ic("bell", 20, "#8A8A92" if s.startswith("ter") and "lewat" in s else "#C4161C")}'
                   f'<div style="flex:1"><div style="font-size:13.5px;font-weight:500">{j}</div><div class="small">{w}</div></div>'
                   f'{chip(s, "c-gr" if "lewat" in s else "c-lo")}</div>' for j, w, s in jad)
    return p07_body() + f"""<div class="scrim"></div>
<div class="sheet"><div class="grab"></div>
 <div style="font-size:18px;font-weight:500">Pengingat</div><div class="sub" style="margin-bottom:12px">Tugas Besar DPPL</div>
 <div class="row" style="padding:4px 0 10px"><span style="flex:1;font-size:14px">Aktifkan pengingat</span><span class="sw"></span></div>
 <div class="small" style="margin-bottom:2px">H-3 hari, H-1 hari, H-3 jam sebelum tenggat</div>
 {rows}
 <div class="row" style="background:#F3F3F5;border-radius:8px;padding:8px 10px;margin:10px 0 14px;gap:8px">
  {ic('info', 18, '#5E5E66')}<span class="sub">Pengingat dibatalkan otomatis jika tugas selesai.</span></div>
 <div class="btn">Simpan</div></div>"""


def p10():
    mk = ''.join(f'<div class="row" style="padding:5px 0"><span class="chk{" on" if on else ""}">'
                 f'{ic("check", 16, "#fff") if on else ""}</span><span style="font-size:13.5px">{n}</span></div>'
                 for n, on in [('Rekayasa Perangkat Lunak', True), ('Basis Data', True),
                               ('Pemrograman Perangkat Bergerak', True), ('Kecerdasan Buatan', False),
                               ('Jaringan Komputer', False)])
    pr = ''.join(f'<div class="row" style="gap:6px"><span class="chk{" on" if on else ""}">{ic("check", 16, "#fff") if on else ""}'
                 f'</span>{prio(p)}</div>' for p, on in [('Tinggi', True), ('Sedang', True), ('Rendah', False)])
    return p05_body() + f"""<div class="scrim"></div>
<div class="sheet"><div class="grab"></div>
 <div style="font-size:18px;font-weight:500;margin-bottom:6px">Filter</div>
 <div class="sec" style="margin-top:4px">Mata kuliah</div>{mk}
 <div class="sec">Rentang tenggat</div>
 <div class="row" style="gap:8px"><div class="field" style="flex:1;margin:0"><span class="lb">Dari</span>14 Des 2026</div>
  <div class="field" style="flex:1;margin:0"><span class="lb">Sampai</span>20 Des 2026</div></div>
 <div class="sec">Prioritas</div><div class="row" style="gap:16px">{pr}</div>
 <div class="row" style="gap:10px;margin-top:18px"><div class="btn o" style="flex:1">Reset</div>
  <div class="btn" style="flex:1">Terapkan</div></div></div>"""


def p11():
    # Desember 2026: tanggal 1 jatuh pada Selasa
    marks = {15: 'var(--hi)', 16: 'var(--hi)', 17: 'var(--md)'}  # hanya tugas yang lolos filter aktif
    cells = ''.join(f'<div class="small" style="text-align:center;font-weight:500">{d}</div>' for d in 'SSRKJSM')
    cells += '<div></div>'  # Senin 30 Nov dikosongkan
    for d in range(1, 32):
        sel = d == 16
        today = d == 14
        st = ('background:var(--p);color:#fff;' if sel else '') + ('border:1.5px solid var(--p);' if today and not sel else '')
        dot = (f'<span style="position:absolute;bottom:3px;left:50%;margin-left:-3px;width:6px;height:6px;border-radius:3px;'
               f'background:{"#fff" if sel else marks[d]}"></span>') if d in marks else ''
        cells += (f'<div style="position:relative;height:38px;display:flex;align-items:center;justify-content:center">'
                  f'<span style="width:34px;height:34px;border-radius:17px;display:flex;align-items:center;'
                  f'justify-content:center;font-size:13.5px;{st}">{d}</span>{dot}</div>')
    b = statusbar() + appbar('Kalender', actions=f'<span class="ib">{ic("filter")}</span>') + f"""
<div class="content">
 <div class="card" style="padding:8px 10px 6px">
  <div class="row" style="margin-bottom:4px"><span class="ib">{ic('left')}</span>
   <span style="flex:1;text-align:center;font-size:16px;font-weight:500">Desember 2026</span><span class="ib">{ic('right')}</span></div>
  <div style="display:grid;grid-template-columns:repeat(7,1fr);row-gap:0">{cells}</div></div>
 <div class="row" style="gap:6px;margin:0 2px 8px">{chip('Tinggi, Sedang', 'c-rd')}{chip('3 mata kuliah', 'c-rd')}
  {chip('14–20 Des', 'c-rd')}</div>
 <div class="sec" style="margin-top:4px">Rabu, 16 Desember 2026</div>
 {task_item(TUGAS[0])}
</div>""" + nav('Kalender')
    return b


def p12():
    rows = [('Tugas Besar DPPL', 'Rekayasa Perangkat Lunak', 'Rab, 16 Des · 23.59', '4,0', 'D 4 · S 4 · K 4'),
            ('Laporan Praktikum Modul 6', 'Pemrograman Perangkat Bergerak', 'Sel, 15 Des · 21.00', '3,5', 'D 4 · S 3 · K 3'),
            ('Kuis Normalisasi', 'Basis Data', 'Kam, 17 Des · 08.00', '3,5', 'D 4 · S 3 · K 3'),
            ('Resume Bab Pencarian Heuristik', 'Kecerdasan Buatan', 'Jum, 18 Des · 23.59', '3,2', 'D 3 · S 3 · K 4')]
    items = ''.join(f'<div class="item" style="align-items:center"><span style="width:30px;height:30px;border-radius:15px;'
                    f'background:{"var(--p)" if i == 0 else "var(--pl)"};color:{"#fff" if i == 0 else "var(--p)"};font-weight:700;'
                    f'display:flex;align-items:center;justify-content:center;flex:none">{i + 1}</span>'
                    f'<div style="flex:1;min-width:0"><div class="t">{j}</div><div class="sub">{m}</div>'
                    f'<div class="small">{t} · {f}</div></div>'
                    f'<div style="text-align:center"><div style="font-size:17px;font-weight:700;color:var(--p)">{s}</div>'
                    f'<div class="small">skor P</div></div><span style="color:#B0B0B6">{ic("drag", 22)}</span></div>'
                    for i, (j, m, t, s, f) in enumerate(rows))
    b = statusbar() + appbar('Rekomendasi Prioritas', back=True) + f"""
<div class="content nonav">
 <div class="row" style="background:#fff;border-radius:12px;padding:10px 12px;margin-bottom:10px;gap:8px;align-items:flex-start">
  {ic('info', 20, '#C4161C')}<span style="font-size:12.5px">Dihitung dari tenggat 50%, SKS 30%, dan tingkat kesulitan 20%.
  Urutan ini hanya saran; tahan dan geser item untuk mengatur urutan sendiri.</span></div>
 {items}
</div>"""
    return b


def p13_body(anggota=ANGGOTA):
    ang = ''.join(f'<div style="padding:8px 0;border-top:{"none" if i == 0 else "1px solid var(--line)"}">'
                  f'<div class="row"><div style="flex:1"><span style="font-size:13.5px;font-weight:500">{n}</span>'
                  f'{" " + chip("Ketua", "c-rd") if r == "Ketua" else ""}<div class="small">{nim}</div></div>'
                  f'<span style="font-size:13px;font-weight:500">{p}%</span></div><div style="margin-top:5px">{bar(p, p == 100)}</div></div>'
                  for i, (n, nim, r, p) in enumerate(anggota))
    return statusbar() + appbar('Koordinasi Tugas Besar', back=True) + f"""
<div class="content nonav">
 <div class="card"><div style="font-size:18px;font-weight:500">Tugas Besar DPPL</div>
  <div class="sub">Rekayasa Perangkat Lunak</div>
  <div class="row" style="margin-top:6px;gap:6px">{ic('clock', 17, '#C4161C')}<span style="font-size:13px">Rab, 16 Des 2026 · 23.59</span>
   <span class="sp"></span>{chip('2 hari lagi', 'c-rd')}</div></div>
 <div class="card"><div class="h">Progres kelompok 50%</div>{bar(50, h=10)}
  <div class="small" style="margin-top:6px">3 dari 6 sub-tugas selesai</div></div>
 <div class="card"><div class="h">Anggota <span class="small">{len(anggota)} orang</span></div>{ang}</div>
 <div class="row" style="gap:10px"><div class="btn o" style="flex:1">{ic('add', 18)} Tambah via NIM</div>
  <div class="btn" style="flex:1">{ic('group', 18, '#fff')} Bagi Sub-tugas</div></div>
</div>"""


def p13():
    return p13_body()


def p14():
    return p13_body(ANGGOTA[:3]) + f"""<div class="scrim"></div>
<div class="sheet"><div class="grab"></div>
 <div style="font-size:18px;font-weight:500;margin-bottom:14px">Tambah Anggota</div>
 <div class="field" style="border-color:var(--p);border-width:2px"><span class="lb" style="color:var(--p)">NIM anggota</span>1301223042</div>
 <div class="row" style="background:var(--lob);border-radius:8px;padding:10px 12px;gap:10px;margin-bottom:6px">
  {ic('check', 20, '#2E7D32')}<div><div style="font-size:13.5px;font-weight:500">Dewi Anggraini</div>
  <div class="small">NIM terdaftar · S1 Informatika</div></div></div>
 <div class="small" style="margin:0 2px 16px">Jika NIM tidak terdaftar, muncul pesan “NIM anggota tidak ditemukan”.</div>
 <div class="row" style="gap:10px"><div class="btn o" style="flex:1">Batal</div><div class="btn" style="flex:1">Tambahkan</div></div>
</div>"""


def p15():
    rows = ''.join(f'<div style="padding:9px 0;border-top:{"none" if i == 0 else "1px solid var(--line)"}">'
                   f'<div class="row"><span style="flex:1;font-size:13.5px;font-weight:500">{j}</span>'
                   f'{chip("Selesai", "c-lo") if d else chip("Belum selesai", "c-gr")}</div>'
                   f'<div class="dd" style="margin-top:6px;height:34px">{ic("person", 18, "#5E5E66")}'
                   f'<span style="flex:1;margin-left:6px">{a}</span>{ic("down", 18)}</div></div>'
                   for i, (j, a, d) in enumerate(SUBTUGAS))
    b = statusbar() + appbar('Pembagian Sub-tugas', back=True) + f"""
<div class="content nonav">
 <div class="sub" style="margin:0 2px 8px">Tugas Besar DPPL · pilih anggota untuk setiap sub-tugas</div>
 <div class="card">{rows}</div>
 <div class="btn">Simpan Pembagian</div>
 <div style="position:absolute;left:12px;right:12px;bottom:12px;background:#323232;color:#fff;border-radius:6px;
  padding:12px 14px;font-size:13.5px;box-shadow:0 3px 8px rgba(0,0,0,.3)">Pembagian tersimpan</div>
</div>"""
    return b


def p16():
    data = [('23–29 Nov', 3), ('30 Nov–6 Des', 5), ('7–13 Des', 4), ('14–20 Des', 4)]
    bars = ''.join(f'<div style="flex:1;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%">'
                   f'<span style="font-size:12px;font-weight:500;margin-bottom:3px">{v}</span>'
                   f'<span style="width:34px;height:{v * 24}px;border-radius:6px 6px 0 0;background:{"var(--p)" if i == 3 else "#E9A3A6"}"></span>'
                   f'<span class="small" style="margin-top:5px;text-align:center;font-size:10.5px">{w}</span></div>'
                   for i, (w, v) in enumerate(data))
    b = statusbar() + appbar('Analitik Tugas') + f"""
<div class="content">
 <div class="card"><div class="h">Beban tugas mingguan</div>
  <div class="small" style="margin-bottom:8px">Jumlah tugas per minggu (Senin–Minggu) berdasarkan tenggat</div>
  <div style="height:170px;display:flex;gap:6px;border-bottom:1px solid var(--line);padding-bottom:0">{bars}</div></div>
 <div class="card row" style="gap:16px">
  <div style="width:96px;height:96px;border-radius:48px;background:conic-gradient(var(--ok) 0 85%,#E6E6E9 85% 100%);
   display:flex;align-items:center;justify-content:center;flex:none"><div style="width:72px;height:72px;border-radius:36px;
   background:#fff;display:flex;align-items:center;justify-content:center;font-size:20px;font-weight:700">85%</div></div>
  <div><div style="font-size:16px;font-weight:500">Ketepatan 85%</div>
   <div class="sub" style="margin-top:4px">11 dari 13 tugas selesai sebelum tenggat</div>
   <div class="small" style="margin-top:6px">Semester Ganjil 2026/2027</div></div></div>
 <div class="card row" style="gap:8px;padding:10px 12px">{ic('info', 18, '#5E5E66')}
  <span class="small">Jika belum ada data tugas, halaman menampilkan “Data belum cukup untuk dianalisis”.</span></div>
</div>""" + nav('Analitik')
    return b


def p17():
    def notif(title, body, when):
        return (f'<div style="background:rgba(255,255,255,.96);border-radius:18px;padding:12px 14px;margin-bottom:10px;'
                f'box-shadow:0 2px 6px rgba(0,0,0,.2)"><div class="row" style="gap:6px;margin-bottom:6px">'
                f'<span style="width:20px;height:20px;border-radius:6px;background:var(--p);display:flex;align-items:center;'
                f'justify-content:center">{ic("check", 15, "#fff")}</span><span class="small" style="color:var(--tx2)">'
                f'Tel-UTask · {when}</span></div><div style="font-size:14px;font-weight:500">{title}</div>'
                f'<div class="sub" style="margin-top:2px">{body}</div></div>')
    b = statusbar('23.59', light=True).replace('class="sb light"', 'class="sb" style="background:transparent"') + f"""
<div style="position:absolute;inset:0;z-index:-1;background:linear-gradient(160deg,#5B0A0D 0%,#9E1116 45%,#2B2B33 100%)"></div>
<div style="color:#fff;text-align:center;margin-top:46px"><div style="font-size:64px;font-weight:300;line-height:1">23.59</div>
 <div style="font-size:15px;margin-top:6px;opacity:.9">Selasa, 15 Desember 2026</div></div>
<div style="position:absolute;left:12px;right:12px;top:200px">
 {notif('Pengingat: Tugas Besar DPPL', 'Tenggat Rab, 16 Des 2026 23.59 (H-1 hari)', 'sekarang')}
 {notif('Sub-tugas baru', 'Anda ditugaskan: Matriks Kerunutan (Tugas Besar DPPL)', '14 Des 10.05')}
 <div style="color:#fff;opacity:.85;font-size:12px;text-align:center;margin-top:8px">Ketuk notifikasi untuk membuka tugas terkait</div>
</div>"""
    return b


LAYAR = [('P01', 'HalamanLogin', p01), ('P02', 'HalamanSSO', p02), ('P03', 'HalamanBeranda', p03),
         ('P04', 'HalamanProfilKRS', p04), ('P05', 'HalamanDaftarTugas', p05), ('P06', 'FormTugas', p06),
         ('P07', 'HalamanDetailTugas', p07), ('P08', 'HalamanSubTugas', p08), ('P09', 'SheetPengingat', p09),
         ('P10', 'SheetFilter', p10), ('P11', 'HalamanKalender', p11), ('P12', 'HalamanRekomendasi', p12),
         ('P13', 'HalamanTugasBesar', p13), ('P14', 'SheetTambahAnggota', p14),
         ('P15', 'HalamanPembagianSubTugas', p15), ('P16', 'HalamanAnalitik', p16), ('P17', 'NotifikasiTugas', p17)]


def png_path(pid, nama):
    return os.path.join(PNG_DIR, f'{pid}_{nama}.png')


def main():
    os.makedirs(HTML_DIR, exist_ok=True)
    os.makedirs(PNG_DIR, exist_ok=True)
    for pid, nama, fn in LAYAR:
        hp = os.path.join(HTML_DIR, f'{pid}_{nama}.html')
        with open(hp, 'w', encoding='utf-8') as f:
            f.write(page(fn(), f'{pid} {nama}'))
        if '--no-png' in sys.argv:
            continue
        out = png_path(pid, nama)
        subprocess.run([EDGE, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=2',
                        f'--window-size={W},{H}', '--allow-file-access-from-files', f'--screenshot={out}',
                        'file:///' + hp.replace('\\', '/')], check=True, capture_output=True, timeout=60)
        print(out)


if __name__ == '__main__':
    main()
