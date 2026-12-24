# Buka DPPL mentah di Word, perbarui daftar isi/tabel/gambar dan field, simpan .docx final dan .pdf.
# Jika gagal di tengah jalan, dokumen ditutup tanpa menyimpan dan Word ditutup agar tidak ada proses tertinggal.
param([string]$in, [string]$outDocx, [string]$outPdf)
$w = New-Object -ComObject Word.Application
$w.Visible = $false; $w.DisplayAlerts = 0
$d = $null
try {
    $d = $w.Documents.Open($in, $false, $false)
    foreach ($t in $d.TablesOfContents) { $t.Update() | Out-Null }
    $d.Fields.Update() | Out-Null
    foreach ($t in $d.TablesOfContents) { $t.Update() | Out-Null }
    # entri level 4 pada daftar isi tidak ditebalkan agar tidak lebih menonjol dari level 3
    foreach ($t in $d.TablesOfContents) {
        foreach ($p in $t.Range.Paragraphs) { if ($p.Style.NameLocal -eq 'TOC 4') { $p.Range.Font.Bold = 0 } }
    }
    $d.SaveAs2([ref]$outDocx, [ref]16)
    if ($outPdf) { $d.SaveAs2([ref]$outPdf, [ref]17) }
} finally {
    if ($d -ne $null) { try { $d.Close([ref]0) } catch {} }
    try { $w.Quit([ref]0) } catch {}
}
