# Sumber berita dan riset API

Probe: 2026-12-19, curl follow redirect, UA browser Chrome 120 plus feedparser.
Kriteria lolos: HTTP 200, XML valid tanpa JS atau auth, relevan pasar, stabil.

## Feed final per opsi

Indonesia (5 feed gabungan, label sumber per headline): CNBC Indonesia Market,
Tempo Bisnis, Liputan6 Bisnis, Republika Ekonomi, Okezone Economy.
Global (3 feed gabungan): CNBC US Markets, MarketWatch MarketPulse,
Yahoo Finance S and P 500. Gabungan: 8 feed sekaligus.

Perilaku tetap: cache 15 menit, translate cap 40 headline EN, filter keyword
(keyword EN ditambah jobs, payroll, unemployment, gdp, tariff, rally,
selloff, bitcoin, crypto), dedup judul plus link antar feed, 1 feed mati
hanya memunculkan warning nama feed tanpa menggagalkan yang lain.

## Tabel probe Indonesia

| Kandidat | URL final | HTTP | Item | Contoh judul | Keputusan |
|---|---|---:|---:|---|---|
| CNBC Indonesia market | https://www.cnbcindonesia.com/market/rss | 200 | 100 | Kasus Saham DSSA, Supra Sekuritas Disanksi OJK / OJK Bekukan Supra Sekuritas Gegara Transaksi Saham DSSA | PAKAI |
| Tempo bisnis | https://rss.tempo.co/bisnis | 200 | 50 | Mengenal Tepung Terigu Siberia untuk Usaha Roti / Apa yang Ditawarkan Titanium Rusia untuk Industri Nikel Indonesia | PAKAI |
| Liputan6 bisnis | https://feed.liputan6.com/rss/bisnis | 200 | 50 | Top 3: Menjajal Shinkansen Nozomi / Harga Emas Hari Ini Anjlok Terseret Lonjakan Dolar AS | PAKAI |
| Republika ekonomi | https://www.republika.co.id/rss/ekonomi | 200 | 15 | BPS Tingkatkan Peran Strategis Indonesia dalam Kerja Sama Statistik China ASEAN / KBN Siapkan Investasi hingga Rp500 Miliar pada 2027 | PAKAI |
| Okezone economy | https://sindikasi.okezone.com/index.php/rss/11/RSS2.0/ | 200 | 50 | Harga BBM hingga Listrik Tak Naik sampai Akhir 2026 / 5 Fakta Rencana Kenaikan Harga Pertalite 2027 | PAKAI |
| Viva bisnis | https://www.viva.co.id/rss/bisnis | 200 HTML | 0 | redirect ke halaman HTML 232040B, bukan XML | TOLAK: tidak ada RSS. Bukti: /rss 404, /feed 404, /rss/bisnis HTML, nol tautan RSS di halaman bisnis |
| Tempo ekonomi | https://rss.tempo.co/ekonomi | 403 | 0 | blokir WAF 5244B | TOLAK varian ini, diganti /bisnis yang 200 |
| Liputan6 varian lama | https://www.liputan6.com/rss/bisnis | 404 | 0 | Not Found 63514B | TOLAK varian ini, host benar feed.liputan6.com dari tautan halaman |
| Okezone varian umum | https://economy.okezone.com/rss | 200 HTML | 0 | redirect ke HTML 198930B | TOLAK varian ini, id 11 dari tautan sindikasi di homepage economy |
| IDX announcements | https://www.idx.co.id/id/pengumuman/emiten | 403 | 0 | Cloudflare Just a moment 5295B, /rss juga 403 | TOLAK: tanpa RSS publik, butuh JS dan lolos Cloudflare |
| OJK siaran pers | https://www.ojk.go.id/id/berita-dan-kegiatan/siaran-pers/default.aspx | 200 HTML | 0 | halaman 396879B, nol tautan RSS, /id/rss 404 SharePoint | TOLAK: tanpa RSS, scraping SharePoint rapuh |

## Tabel probe global

| Kandidat | URL final | HTTP | Item | Contoh judul | Keputusan |
|---|---|---:|---:|---|---|
| CNBC US markets | https://www.cnbc.com/id/100003114/device/rss/rss.html | 200 | 30 | Anthropic soars 12 percent above 2 trillion market cap / Similarity to 1929 as markets head to record options expiry | PAKAI, baseline |
| MarketWatch MarketPulse | https://www.marketwatch.com/rss/marketpulse | 200 | 30 | Jobless claims fall to lowest level since mid May / Jobless claims stay low in latest week | PAKAI, redirect feeds.content.dowjones.io |
| Yahoo Finance SP500 | https://feeds.finance.yahoo.com/rss/2.0/headline?s=%5EGSPC&region=US&lang=en-US | 200 | 17 | Micron, Sandisk, Nvidia, CrowdStrike, Tesla, and More Stocks That Explain Today Market / Wall Street stocks rally rolls on | PAKAI |
| MarketWatch topstories | https://www.marketwatch.com/rss/topstories | 200 | 10 | nasihat keuangan personal, bukan pasar | TOLAK varian ini, marketpulse lebih relevan |
| Yahoo varian portal | https://finance.yahoo.com/news/rssindex | 404 | 0 | Not Found 4514B, /rss/ juga 404 | TOLAK varian ini, feed per simbol masih jalan |
| Yahoo JKSE | feed per simbol s=%5EJKSE | 200 | 11 | Indonesian stocks fall for third day on foreign selling / Indonesia stocks hit six year low as MSCI warning deepens selloff | TOLAK: bahasa Inggris, opsi ID tetap murni ID |
| Reuters business | https://www.reuters.com/rssfeed/businessNews | 401 | 0 | halaman blokir 774B | TOLAK: diblokir tanpa auth |

Live fetch 1x tiap feed final tercatat di kolom Item di atas, total 265 ID
plus 77 global. Semua HTTP 200 pada 2026-12-19.

## Tabel riset API monitoring

Implementasi kode API key TIDAK dilakukan karena tanpa key user. Riset saja.

| API | Cakupan JKSE atau IDX | Free tier | Butuh key | Verdict |
|---|---|---|---|---|
| TwelveData | Ya, exchange XIDX tersedia di katalog | Basic gratis 8 kredit per mnt, 800 per hari | Ya | Kandidat bila user sediakan key, belum diimplementasi |
| Alpha Vantage | Terbatas, ekuitas global pakai sufiks exchange tapi Asia tidak pasti untuk .JK | Gratis 25 req per hari | Ya | TIDAK, limit terlalu kecil untuk monitoring |
| FMP | Terbatas, 70rb sekuritas 60 exchange tapi tier Basic gratis tidak termasuk data negara dan simbol non US | Basic 0 dolar | Ya | TIDAK, IDX hanya tier berbayar |
| IDX unofficial /primary/... | Ya penuh: ringkasan saham, broker, indeks, histori per kode, kalender | Gratis tanpa key, endpoint JSON di balik halaman idx.co.id | Tidak | TIDAK untuk app, Cloudflare 403 dan tantang bot acak plus struktur tak resmi bisa berubah |
| Investing.com | Tidak via jalur resmi, tanpa API publik dan investpy tak terawat | Tidak ada | Ya bila jalur komersial | TIDAK |

Contoh snippet env key TwelveData, 10 baris, bila suatu saat dipakai:

```python
import os
import urllib.request, json
key = os.environ["TWELVEDATA_KEY"]
url = f"https://api.twelvedata.com/time_series?symbol=BBCA/XIDX&interval=1day&apikey={key}"
with urllib.request.urlopen(url, timeout=20) as r:
    data = json.load(r)
for bar in data.get("values", [])[:5]:
    print(bar["datetime"], bar["close"])
```
