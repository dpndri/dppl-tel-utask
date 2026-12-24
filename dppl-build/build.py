"""Bangun DPPL Tel-UTask.

Pemakaian: python build.py <folder_kerja_sementara>
Hasil mentah: <folder_kerja>/DPPL_mentah.docx; finalisasi (update daftar isi) lewat finalize.ps1.
"""
import os
import sys

from engine import Doc
import konten_awal
import konten_bab1_2
import konten_bab3
import konten_bab3_4

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKPL = os.path.join(BASE, 'SKPL_Tel-UTask_IF-49-08_RevisiC.docx')


def main(work):
    d = Doc(SKPL, os.path.join(work, 'unpacked'))
    konten_awal.halaman_awal(d)
    konten_bab1_2.bab1(d)
    konten_bab1_2.bab2(d)
    konten_bab3.bab3_1(d)
    konten_bab3_4.bab3_2_sampai_4(d)
    out = os.path.join(work, 'DPPL_mentah.docx')
    d.build(out, konten_awal.cover_fix)
    print('mentah:', out)


if __name__ == '__main__':
    main(sys.argv[1])
