import base64
import datetime
import io
import json
import os
import re

import pandas as pd
import pdfplumber
import pypdfium2 as pdfium
import requests
import streamlit as st
import streamlit.components.v1 as components
from openpyxl.styles import Alignment, Font, PatternFill

# =====================================================================
# MUAT FOTO & AUDIO LOKAL KE BASE64 + AMBIL LIRIK OTOMATIS
# =====================================================================
def muat_foto_background(nama_file="bg_mimah.jpeg"):
    """Mengubah file foto lokal menjadi Data URI Base64 agar menyatu di HTML."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    full_path = os.path.join(base_dir, nama_file)
    if os.path.exists(full_path):
        ext = nama_file.rsplit(".", 1)[-1].lower()
        mime = "image/png" if ext == "png" else "image/jpeg"
        with open(full_path, "rb") as f:
            encoded = base64.b64encode(f.read()).decode("utf-8")
        return f"data:{mime};base64,{encoded}"
    return ""


def muat_audio_base64(nama_file="jatuh_hati.mp3"):
    """Mengubah file audio lokal menjadi Data URI Base64."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    full_path = os.path.join(base_dir, nama_file)
    if os.path.exists(full_path):
        with open(full_path, "rb") as f:
            encoded = base64.b64encode(f.read()).decode("utf-8")
        return f"data:audio/mpeg;base64,{encoded}"
    return ""


@st.cache_data(ttl=86400)
def ambil_lirik_otomatis(judul, artis):
    """Mengambil lirik tersinkronisasi (timestamp per detik) dari LRCLIB."""
    url = "https://lrclib.net/api/get"
    params = {"track_name": judul, "artist_name": artis}
    try:
        res = requests.get(url, params=params, timeout=5)
        if res.status_code == 200:
            data = res.json()
            synced = data.get("syncedLyrics") or ""
            lirik_list = []
            for baris in synced.splitlines():
                m = re.match(r"\[(\d+):(\d+(?:\.\d+)?)\]\s*(.*)", baris)
                if m:
                    menit = int(m.group(1))
                    detik = float(m.group(2))
                    teks = m.group(3).strip()
                    if teks:
                        lirik_list.append({
                            "time": round(menit * 60 + detik, 2),
                            "text": teks
                        })
            if lirik_list:
                return lirik_list
    except Exception:
        pass
    # Fallback jika offline / API tidak merespons
    return [
        {"time": 0, "text": "♪ (Spesial untuk Mimah tersayang 💖)"},
        {"time": 15, "text": "Ada ruang hatiku yang kau temukan"},
        {"time": 21, "text": "Sempat aku lupakan kini kau sentuh"},
        {"time": 28, "text": "Aku bukan jatuh cinta"},
        {"time": 32, "text": "Namun aku jatuh hati"},
        {"time": 42, "text": "Ku terpikat pada tuturmu"},
        {"time": 45.5, "text": "Aku tersihir jiwamu"},
        {"time": 50, "text": "Terkagum pada pandangmu"},
        {"time": 54, "text": "Caramu melihat dunia"},
        {"time": 57, "text": "Kuharap kau tahu bahwa ku"},
        {"time": 60.5, "text": "Terinspirasi hatimu"},
        {"time": 65, "text": "Ku tak harus memilikimu"},
        {"time": 68.5, "text": "Tapi bolehkah ku selalu di dekatmu?"},
        {"time": 75, "text": "Ku tak harus memilikimu"},
        {"time": 79, "text": "Tapi bolehkah ku selalu di dekatmu?"},
    ]


BG_FOTO_URI = muat_foto_background("bg_mimah.jpeg")
AUDIO_URI = muat_audio_base64("jatuh_hati.mp3")
LIRIK_JSON = json.dumps(ambil_lirik_otomatis("Jatuh Hati", "Raisa"), ensure_ascii=False)

# =====================================================================
# KONFIGURASI HALAMAN STREAMLIT
# =====================================================================
st.set_page_config(
    page_title="Spesial dari Repan untuk Mimah 💙",
    page_icon="🌸",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# =====================================================================
# 30 KATA PENYEMANGAT HARIAN UNTUK MIMAH
# =====================================================================
KATA_SEMANGAT_30_HARI = [
    "Awali hari ini dengan senyum paling manis ya, Mimah. Pelan-pelan aja ngerjainnya, aku selalu dukung kamu dari sini 💙",
    "Semangat ngurusin angka dan rekening korannya hari ini! Secapek apa pun kerjaannya, di mataku kamu tetap yang paling hebat.",
    "Jangan lupa minum air putih dulu sebelum lanjut cek mutasi ya sayang. Kesehatan kamu jauh lebih penting dari angka mana pun.",
    "Kalau ketemu data yang bikin pusing, berhenti sebentar terus tarik napas. Tarik, hembuskan... nah, sekarang pasti jauh lebih tenang.",
    "Terima kasih ya sudah selalu kerja keras dan teliti setiap harinya. Usaha kamu sekarang pasti berbuah hal-hal baik ke depannya.",
    "Selesaikan satu per satu dengan santai ya cantik, jangan buru-buru. Nanti kalau sudah selesai, waktunya istirahat dan makan enak!",
    "Nggak kerasa ya sudah sejauh ini kamu berjuang. Aku selalu bangga banget lihat ketekunan kamu setiap hari, Mimah 💙",
    "Semoga semua urusan dan laporan kamu hari ini dilancarkan tanpa ada selisih satu rupiah pun!",
    "Kalau mata sudah mulai lelah lihat layar laptop, pejamkan sebentar 5 menit ya sayang. Jangan dipaksain terus-terusan.",
    "Kamu itu teliti, sabar, dan kuat. Apa pun kerjaan yang numpuk hari ini pasti bisa kamu bereskan dengan rapi.",
    "Jangan lupa makan siang tepat waktu ya, Mimah! Biar energinya penuh lagi dan fokusnya nggak buyar.",
    "Setiap baris data yang selesai kamu rapikan hari ini adalah langkah kecil menuju hari esok yang lebih ringan.",
    "Tetap semangat ya manis! Kalau butuh teman cerita atau sekadar pengen ngeluh capek, aku selalu siap dengerin kapan pun.",
    "Jangan lupa apresiasi diri kamu sendiri hari ini ya. Kamu sudah bertahan dan kasih yang terbaik sejauh ini.",
    "Semoga rezeki, kebahagiaan, dan kemudahan selalu mengalir deras buat kamu hari ini dan seterusnya.",
    "Fokus boleh, serius juga boleh, tapi senyum manisnya jangan sampai hilang ya hari ini 💙",
    "Kamu berhak bangga sama semua pencapaian kecil maupun besar yang sudah kamu lalui sampai detik ini.",
    "Aku ingin menjadi kamera laptop kerjamu, alasannya? agar aku bisa mengawali hariku dengan melihat senyum manismu dipagi hari, setiap hari.",
    "Kerjaan memang nggak akan ada habisnya, jadi pastikan kamu tetap kasih ruang buat diri sendiri untuk bahagia ya.",
    "Semangat terus ya Mimah sayang! Dedikasi dan kesabaran kamu selama ini selalu bikin aku kagum.",
    "Semoga hati kamu hari ini secerah langit biru, bebas dari rasa cemas, dan penuh hal-hal menyenangkan 💙",
    "Ketelitian kamu memang luar biasa, tapi jangan terlalu keras sama diri sendiri ya. Kamu sudah melakukan yang terbaik.",
    "Nanti kalau kerjaan sudah beres, jangan lupa kasih hadiah kecil buat diri sendiri—alpukat kocok atau istirahat yang nyenyak!",
    "Tetap jaga ritme kerja dan jangan begadang ya malam ini. Besok masih ada hari baru yang menanti senyum cantikmu.",
    "Kalau lagi sibuk-sibuknya, ingat untuk tetap tenang. Aku yakin kamu bisa lewatin semuanya dengan mulus. Semangat!",
    "Setiap tetes lelahmu hari ini insyaAllah jadi berkah dan kebaikan buat masa depan kamu nanti.",
    "Tarik napas dalam-dalam, terus senyum sebentar ke layar ini—nah gitu dong, makin cantik kalau lagi semangat 💙",
    "Kamu sudah berjuang luar biasa hebat sampai titik ini. Tinggal selangkah lagi, tetap jaga kesehatan ya!",
    "Jangan lupa bersyukur sudah diberi kesehatan dan kekuatan sampai hari ini. Aku selalu bersyukur dan bangga punya kamu.",
    "Apa pun hasilnya nanti, kerja keras kamu sudah sangat luar biasa. Di hatiku, kamu selalu jadi juaranya, Mimah tersayang 💙"
]

hari_ini = datetime.date.today()
indeks_pesan = hari_ini.toordinal() % 30

# =====================================================================
# CSS: KANVAS FULLSCREEN, TOMBOL CONVERT FIXED & DIALOG GLASSMORPHISM
# =====================================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500;1,600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

    /* Sembunyikan UI bawaan Streamlit */
    #MainMenu, header, footer, [data-testid="stToolbar"], [data-testid="stDecoration"], [data-testid="stStatusWidget"] {
        display: none !important;
    }

    html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], .block-container {
        background: transparent !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        color: #0f172a !important;
        overflow: hidden !important;
    }

    .block-container {
        max-width: 100% !important;
        padding: 0 !important;
        margin: 0 !important;
    }

    /* Kanvas Padang Bunga Full-Screen */
    iframe[title="streamlit_components_v1.html_v1"],
    .stApp iframe {
        position: fixed !important;
        top: 0 !important;
        left: 0 !important;
        width: 100vw !important;
        height: 100vh !important;
        border: none !important;
        z-index: 1 !important;
    }

    /* Posisikan div.stButton di Pojok Kanan Bawah sejajar panel kontrol */
    div.stButton {
        position: fixed !important;
        bottom: 20px !important;
        right: 224px !important;
        z-index: 999 !important;
        width: auto !important;
        margin: 0 !important;
    }
    div.stButton > button {
        border-radius: 999px !important;
        background: linear-gradient(135deg, #fff1f2 0%, #ffe4e6 100%) !important;
        backdrop-filter: blur(16px) !important;
        -webkit-backdrop-filter: blur(16px) !important;
        border: 1px solid #fecdd3 !important;
        color: #881337 !important;
        font-size: 0.78rem !important;
        font-weight: 700 !important;
        padding: 0.5rem 1.3rem !important;
        box-shadow: 0 10px 26px rgba(225, 29, 72, 0.14) !important;
        transition: all 0.25s ease !important;
    }
    div.stButton > button p {
        color: #881337 !important;
        font-size: 0.78rem !important;
        margin: 0 !important;
    }
    div.stButton > button:hover {
        transform: translateY(-2px) !important;
        background: linear-gradient(135deg, #ffe4e6 0%, #fecdd3 100%) !important;
        box-shadow: 0 12px 28px rgba(225, 29, 72, 0.22) !important;
    }

    /* =================================================================
       STYLING MODAL DIALOG KONVERTER BSI — ROMANTIC BLUSH GLASS
       ================================================================= */
    [data-testid="stDialog"] {
        background: rgba(76, 5, 25, 0.14) !important;
        backdrop-filter: blur(6px) !important;
        -webkit-backdrop-filter: blur(6px) !important;
    }

    [data-testid="stDialog"] > div,
    [data-testid="stDialog"] > div > div {
        background: transparent !important;
        box-shadow: none !important;
    }

    [data-testid="stDialog"] [role="dialog"] {
        background: linear-gradient(160deg, rgba(255, 255, 255, 0.88) 0%, rgba(255, 241, 242, 0.82) 100%) !important;
        backdrop-filter: blur(26px) saturate(180%) !important;
        -webkit-backdrop-filter: blur(26px) saturate(180%) !important;
        border: 1.5px solid rgba(255, 255, 255, 0.95) !important;
        border-radius: 28px !important;
        color: #4c0519 !important;
        box-shadow: 0 24px 55px rgba(159, 18, 57, 0.14), 0 4px 16px rgba(15, 23, 42, 0.06) !important;
        padding: 1.6rem 1.9rem !important;
        overflow: hidden !important;
    }

    [data-testid="stDialog"] [role="dialog"] > div {
        background: transparent !important;
    }

    /* Tombol Close (X) — Soft Rose */
    [data-testid="stDialog"] button[aria-label="Close"] {
        background: rgba(255, 241, 242, 0.9) !important;
        border: 1px solid #fecdd3 !important;
        border-radius: 999px !important;
        color: #9f1239 !important;
        width: 34px !important;
        height: 34px !important;
        transition: all 0.25s ease !important;
    }
    [data-testid="stDialog"] button[aria-label="Close"]:hover {
        background: #ffe4e6 !important;
        border-color: #fda4af !important;
        color: #e11d48 !important;
        transform: rotate(90deg) !important;
    }
    [data-testid="stDialog"] button[aria-label="Close"] svg {
        fill: currentColor !important;
        stroke: currentColor !important;
    }

    /* Judul & Teks Utama Dialog */
    [data-testid="stDialog"] h2 {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 1.32rem !important;
        font-weight: 700 !important;
        color: #881337 !important;
        letter-spacing: -0.02em !important;
        margin-bottom: 0.55rem !important;
    }
    [data-testid="stDialog"] p,
    [data-testid="stDialog"] span,
    [data-testid="stDialog"] label,
    [data-testid="stDialog"] small {
        color: #4c0519 !important;
    }

    /* Banner Ucapan Penyemangat Harian — Warm & Romantic */
    .daily-banner {
        position: relative !important;
        background: linear-gradient(135deg, #fff1f2 0%, #ffe4e6 50%, #fdf2f8 100%) !important;
        border: 1px solid #fecdd3 !important;
        border-radius: 22px !important;
        padding: 1.35rem 1.8rem 1.25rem !important;
        text-align: center !important;
        margin-bottom: 1.15rem !important;
        box-shadow: 0 10px 28px rgba(225, 29, 72, 0.08), inset 0 1px 0 rgba(255, 255, 255, 0.85) !important;
        overflow: hidden !important;
    }

    .daily-banner::before {
        content: "“" !important;
        position: absolute !important;
        top: -12px !important;
        left: 16px !important;
        font-family: Georgia, serif !important;
        font-size: 4.5rem !important;
        line-height: 1 !important;
        color: rgba(244, 63, 94, 0.14) !important;
        pointer-events: none !important;
    }

    .daily-badge {
        display: inline-block !important;
        padding: 0.28rem 1rem !important;
        border-radius: 999px !important;
        background: rgba(255, 255, 255, 0.9) !important;
        border: 1px solid #fecdd3 !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 0.7rem !important;
        font-weight: 700 !important;
        letter-spacing: 0.12em !important;
        text-transform: uppercase !important;
        color: #be123c !important;
        margin-bottom: 0.65rem !important;
        box-shadow: 0 2px 8px rgba(225, 29, 72, 0.08) !important;
    }

    .daily-quote {
        position: relative !important;
        z-index: 1 !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-style: normal !important;
        font-size: 0.98rem !important;
        font-weight: 500 !important;
        color: #4c0519 !important;
        margin: 0 auto !important;
        max-width: 92% !important;
        line-height: 1.6 !important;
        letter-spacing: -0.01em !important;
    }

    /* Area Dropzone Upload PDF — Soft Blush Dashed */
    [data-testid="stFileUploaderDropzone"] {
        background: rgba(255, 255, 255, 0.78) !important;
        border-radius: 20px !important;
        border: 1.5px dashed #fda4af !important;
        padding: 1.15rem 1.35rem !important;
        transition: all 0.25s ease !important;
    }
    [data-testid="stFileUploaderDropzone"]:hover {
        background: #fff1f2 !important;
        border-color: #f43f5e !important;
        box-shadow: 0 8px 22px rgba(244, 63, 94, 0.1) !important;
    }
    [data-testid="stFileUploaderDropzone"] small {
        color: #9f1239 !important;
        opacity: 0.8 !important;
    }
    [data-testid="stFileUploaderDropzone"] button {
        background: linear-gradient(135deg, #f43f5e 0%, #fb7185 100%) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 999px !important;
        padding: 0.44rem 1.25rem !important;
        font-weight: 600 !important;
        box-shadow: 0 6px 16px rgba(244, 63, 94, 0.28) !important;
        transition: transform 0.2s ease, box-shadow 0.2s ease !important;
    }
    [data-testid="stFileUploaderDropzone"] button:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 8px 20px rgba(244, 63, 94, 0.36) !important;
    }
    [data-testid="stFileUploaderDropzone"] button span,
    [data-testid="stFileUploaderDropzone"] button p,
    [data-testid="stFileUploaderDropzone"] button svg {
        color: #ffffff !important;
        fill: #ffffff !important;
    }

    /* Daftar file yang sudah dipilih */
    [data-testid="stFileUploaderFile"] {
        background: rgba(255, 255, 255, 0.92) !important;
        border: 1px solid #ffe4e6 !important;
        border-radius: 14px !important;
        padding: 0.45rem 0.85rem !important;
        margin-top: 0.55rem !important;
    }

    /* Metric Cards hasil konversi */
    [data-testid="stDialog"] [data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.86) !important;
        border: 1px solid #fecdd3 !important;
        border-radius: 18px !important;
        padding: 0.8rem 1rem !important;
        box-shadow: 0 6px 16px rgba(225, 29, 72, 0.06) !important;
    }
    [data-testid="stDialog"] [data-testid="stMetricLabel"] p {
        color: #9f1239 !important;
        font-size: 0.75rem !important;
        font-weight: 600 !important;
    }
    [data-testid="stDialog"] [data-testid="stMetricValue"] div {
        color: #4c0519 !important;
        font-size: 1.05rem !important;
        font-weight: 700 !important;
    }

    /* Tombol Download Excel — Rose Romantic Gradient */
    div.stDownloadButton > button {
        border-radius: 999px !important;
        background: linear-gradient(135deg, #e11d48 0%, #fb7185 100%) !important;
        color: #ffffff !important;
        border: none !important;
        font-weight: 600 !important;
        padding: 0.6rem 1.6rem !important;
        box-shadow: 0 8px 24px rgba(225, 29, 72, 0.28) !important;
        transition: all 0.22s ease !important;
    }
    div.stDownloadButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 12px 28px rgba(225, 29, 72, 0.36) !important;
    }
    div.stDownloadButton > button p {
        color: #ffffff !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# =====================================================================
# LOGIKA PARSER & VALIDASI BSI
# =====================================================================
POLA_TANGGAL = re.compile(r"^\d{4}-\d{2}-\d{2}$")
POLA_JAM_FT = re.compile(r"^(\d{2}:\d{2}:\d{2})(FT[0-9A-Z]{10}(?:\\[A-Z0-9]{3})?)(.*)$")
POLA_JAM_SAJA = re.compile(r"^(\d{2}:\d{2}:\d{2})(.*)$")
POLA_FT_SAJA = re.compile(r"^(FT[0-9A-Z]{10}(?:\\[A-Z0-9]{3})?)(.*)$")
POLA_ANGKA = re.compile(r"^(\d[\d,]*\.\d{2})(DB|CR)?$")
DAFTAR_MATA_UANG = ("IDR", "USD", "SGD", "EUR")
POSISI_KOLOM_DEFAULT = {"deskripsi": 172.5, "mata_uang": 398.2}
TOLERANSI_SEBARIS = 2.0
JARAK_MAKSIMAL_DESKRIPSI = 6.0
JUDUL_KOLOM = ["Date", "FT Number", "Description", "Currency", "Amount", "DB", "CR", "Balance"]

def ubah_ke_angka(teks):
    if not teks: return None
    try: return float(teks.replace(",", ""))
    except ValueError: return None

def ke_sen(nilai):
    return int(round(float(nilai) * 100))

def cari_posisi_kolom(daftar_kata):
    posisi = dict(POSISI_KOLOM_DEFAULT)
    for kd in [k for k in daftar_kata if k["text"] == "Description"]:
        for km in [k for k in daftar_kata if k["text"] == "Currency"]:
            if abs(kd["top"] - km["top"]) < 3:
                return {"deskripsi": kd["x0"], "mata_uang": km["x0"]}
    return posisi

def parse_metadata(teks):
    meta = {}
    pola_map = {
        "Account": r"Account\s*:\s*(\d+)",
        "Period": r"Date\s*:\s*(.+)",
        "Opening Balance": r"Opening Balance\s*:\s*IDR\s*([\d,\.]+)",
        "Closing Balance": r"Closing Balance\s*:\s*IDR\s*([\d,\.]+)",
        "Total Debit Amount": r"Total Debit Amount\s*:?\s*IDR\s*([\d,\.]+)",
        "Total Debit Record": r"Total Debit Record\s*:\s*(\d+)",
        "Total Credit Amount": r"Total Credit Amount\s*:?\s*IDR\s*([\d,\.]+)",
        "Total Credit Record": r"Total Credit Record\s*:\s*(\d+)",
        "Branch": r"Branch\s*:\s*([A-Z0-9]+)",
    }
    for k, p in pola_map.items():
        m = re.search(p, teks)
        meta[k] = m.group(1).strip() if m else ""
    return meta

def ekstrak_kata_pdfium(halaman_pdfium):
    """Mengekstrak daftar kata beserta koordinat titik tengah vertikal (y_mid) top-down."""
    tinggi_halaman = halaman_pdfium.get_height()
    textpage = halaman_pdfium.get_textpage()
    jumlah_karakter = textpage.count_chars()
    if jumlah_karakter == 0:
        return [], ""

    teks_penuh = textpage.get_text_range(0, jumlah_karakter)
    daftar_kata = []
    kata_sekarang = []
    x0_min, y0_min, x1_max, y1_max = float("inf"), float("inf"), float("-inf"), float("-inf")

    for idx in range(jumlah_karakter):
        ch = teks_penuh[idx]
        if ch.isspace():
            if kata_sekarang:
                daftar_kata.append({
                    "text": "".join(kata_sekarang),
                    "x0": x0_min,
                    "x1": x1_max,
                    "top": tinggi_halaman - ((y0_min + y1_max) / 2),
                })
                kata_sekarang = []
                x0_min, y0_min, x1_max, y1_max = float("inf"), float("inf"), float("-inf"), float("-inf")
        else:
            left, bottom, right, top = textpage.get_charbox(idx)
            if right >= left and top >= bottom:
                kata_sekarang.append(ch)
                if left < x0_min:
                    x0_min = left
                if right > x1_max:
                    x1_max = right
                if bottom < y0_min:
                    y0_min = bottom
                if top > y1_max:
                    y1_max = top

    if kata_sekarang:
        daftar_kata.append({
            "text": "".join(kata_sekarang),
            "x0": x0_min,
            "x1": x1_max,
            "top": tinggi_halaman - ((y0_min + y1_max) / 2),
        })

    return daftar_kata, teks_penuh

def parse_halaman(halaman_pdfium, nomor_halaman, posisi_terakhir):
    daftar_kata, _ = ekstrak_kata_pdfium(halaman_pdfium)
    if not daftar_kata:
        return [], posisi_terakhir

    posisi = cari_posisi_kolom(daftar_kata)
    if posisi == POSISI_KOLOM_DEFAULT and posisi_terakhir:
        posisi = posisi_terakhir
    batas_kiri, batas_kanan = posisi["deskripsi"] - 8, posisi["mata_uang"] + 20
    jangkar_list = sorted(
        [k for k in daftar_kata if POLA_TANGGAL.match(k["text"]) and k["x0"] < batas_kiri],
        key=lambda k: k["top"],
    )
    if not jangkar_list:
        return [], posisi

    kata_desc = {i: [] for i in range(len(jangkar_list))}
    for kata in daftar_kata:
        xa = kata["x0"]
        if xa < batas_kiri or xa >= batas_kanan:
            continue
        if kata["text"] in DAFTAR_MATA_UANG and xa >= posisi["mata_uang"] - 8:
            continue
        idx = min(range(len(jangkar_list)), key=lambda i: abs(jangkar_list[i]["top"] - kata["top"]))
        if abs(jangkar_list[idx]["top"] - kata["top"]) <= JARAK_MAKSIMAL_DESKRIPSI:
            kata_desc[idx].append(kata)

    hasil = []
    for idx, jangkar in enumerate(jangkar_list):
        sebaris = [k for k in daftar_kata if abs(k["top"] - jangkar["top"]) < TOLERANSI_SEBARIS]
        jam, ft, sisa = "", "", ""
        for k in sorted(sebaris, key=lambda k: k["x0"]):
            if k["x0"] < batas_kiri:
                t_kiri = k["text"]
                m = POLA_JAM_FT.match(t_kiri)
                if m:
                    jam, ft, sisa = m.group(1), m.group(2), m.group(3).strip()
                else:
                    mc = POLA_JAM_SAJA.match(t_kiri)
                    if mc:
                        jam = mc.group(1)
                        if mc.group(2).strip():
                            ft = mc.group(2).strip()
                    else:
                        mf = POLA_FT_SAJA.match(t_kiri)
                        if mf:
                            ft, sisa = mf.group(1), mf.group(2).strip()

        baris_desc = []
        for k in sorted(kata_desc[idx], key=lambda k: k["top"]):
            if not baris_desc or abs(k["top"] - baris_desc[-1][0]["top"]) > 5.0:
                baris_desc.append([k])
            else:
                baris_desc[-1].append(k)

        mata_uang, pot_desc = "", ([sisa] if sisa else [])
        for kelompok_baris in baris_desc:
            for k in sorted(kelompok_baris, key=lambda k: k["x0"]):
                t = k["text"]
                if len(t) > 3 and t[-3:] in DAFTAR_MATA_UANG and k["x1"] > posisi["mata_uang"] + 5:
                    mata_uang, t = t[-3:], t[:-3]
                pot_desc.append(t)

        db, cr, angka = "", "", []
        for k in sorted(sebaris, key=lambda k: k["x0"]):
            t = k["text"]
            if t in DAFTAR_MATA_UANG and posisi["mata_uang"] - 8 <= k["x0"] < batas_kanan:
                mata_uang = t
                continue
            if k["x0"] < batas_kanan:
                continue
            if t == "DB":
                db = "DB"
            elif t == "CR":
                cr = "CR"
            else:
                ma = POLA_ANGKA.match(t)
                if ma:
                    angka.append((k["x0"], ma.group(1)))
                    if ma.group(2) == "DB":
                        db = "DB"
                    elif ma.group(2) == "CR":
                        cr = "CR"
        angka.sort(key=lambda x: x[0])
        hasil.append({
            "Date": f"{jangkar['text']} {jam}".strip(),
            "FT Number": ft,
            "Description": " ".join(pot_desc).strip(),
            "Currency": mata_uang,
            "Amount": ubah_ke_angka(angka[0][1] if len(angka) >= 2 else ""),
            "DB": db,
            "CR": cr,
            "Balance": ubah_ke_angka(angka[-1][1] if angka else ""),
            "Halaman": nomor_halaman,
        })
    return hasil, posisi

def parse_bsi_pdf(pdf_bytes):
    semua, pos = [], None
    dokumen = pdfium.PdfDocument(pdf_bytes)
    try:
        if len(dokumen) == 0:
            return {}, pd.DataFrame()
        _, teks_hal_1 = ekstrak_kata_pdfium(dokumen[0])
        meta = parse_metadata(teks_hal_1 or "")
        for no in range(len(dokumen)):
            b, pos = parse_halaman(dokumen[no], no + 1, pos)
            semua.extend(b)
    finally:
        dokumen.close()
    return meta, pd.DataFrame(semua)

def validasi_hasil(meta, df):
    cek = []
    j_db, j_cr = int((df["DB"] == "DB").sum()), int((df["CR"] == "CR").sum())
    t_db = sum(ke_sen(a) for a, d in zip(df["Amount"], df["DB"]) if d == "DB" and pd.notna(a))
    t_cr = sum(ke_sen(a) for a, c in zip(df["Amount"], df["CR"]) if c == "CR" and pd.notna(a))
    cek.append(("Jumlah transaksi debit", j_db == int(meta.get("Total Debit Record") or 0), f"hasil {j_db} | PDF {meta.get('Total Debit Record', 0)}"))
    cek.append(("Jumlah transaksi kredit", j_cr == int(meta.get("Total Credit Record") or 0), f"hasil {j_cr} | PDF {meta.get('Total Credit Record', 0)}"))
    cek.append(("Total nominal debit", t_db == ke_sen(ubah_ke_angka(meta.get("Total Debit Amount")) or 0), f"hasil {t_db/100:,.2f}"))
    cek.append(("Total nominal kredit", t_cr == ke_sen(ubah_ke_angka(meta.get("Total Credit Amount")) or 0), f"hasil {t_cr/100:,.2f}"))
    return cek

def generate_excel(meta, df, cek):
    out = io.BytesIO()
    baris_list, header_rows, hal_prev = [], [], None
    for _, r in df.iterrows():
        if r["Halaman"] != hal_prev:
            baris_list.append(list(JUDUL_KOLOM))
            header_rows.append(len(baris_list))
            hal_prev = r["Halaman"]
        try: tgl = pd.to_datetime(r["Date"], format="%Y-%m-%d %H:%M:%S").to_pydatetime()
        except ValueError: tgl = r["Date"]
        baris_list.append([tgl, r["FT Number"], r["Description"], r["Currency"], r["Amount"], r["DB"], r["CR"], r["Balance"]])

    # Definisi font Arial 10
    font_header = Font(name="Arial", size=10, bold=True, color="FFFFFF")
    font_data = Font(name="Arial", size=10, bold=False, color="000000")
    font_header_hitam = Font(name="Arial", size=10, bold=True, color="000000")

    with pd.ExcelWriter(out, engine="openpyxl") as writer:
        # 1. Sheet Account Statement
        pd.DataFrame(baris_list, dtype=object).to_excel(writer, index=False, header=False, sheet_name="Account Statement")
        ws = writer.sheets["Account Statement"]
        hfill = PatternFill(start_color="1D4ED8", end_color="1D4ED8", fill_type="solid")

        for rb in range(1, len(baris_list) + 1):
            for ck in range(1, 9):
                sel = ws.cell(row=rb, column=ck)
                if rb in header_rows:
                    sel.fill = hfill
                    sel.font = font_header
                    sel.alignment = Alignment(horizontal="center")
                else:
                    sel.font = font_data
                    if ck in (5, 8):
                        sel.number_format = "#,##0.00"
                        sel.alignment = Alignment(horizontal="right")
                    elif ck == 1:
                        sel.number_format = "yyyy-mm-dd hh:mm:ss"
                        sel.alignment = Alignment(horizontal="center")

        for h, l in {"A": 22, "B": 24, "C": 68, "D": 12, "E": 18, "F": 8, "G": 8, "H": 20}.items():
            ws.column_dimensions[h].width = l
        ws.freeze_panes = "A2"

        # 2. Sheet Account Summary
        meta_items = list(meta.items()) + [("", ""), ("Persembahan", "dibuat dengan sepenuh hati untuk mimah tersayang 💙")]
        pd.DataFrame(meta_items, columns=["Information", "Value"]).to_excel(writer, index=False, sheet_name="Account Summary")
        ws_sum = writer.sheets["Account Summary"]
        for row in ws_sum.iter_rows():
            for sel in row:
                sel.font = font_header_hitam if sel.row == 1 else font_data

        # 3. Sheet Validasi
        pd.DataFrame([(n, "OK" if l else "TIDAK COCOK", r) for n, l, r in cek], columns=["Pemeriksaan", "Status", "Rincian"]).to_excel(writer, index=False, sheet_name="Validasi")
        ws_val = writer.sheets["Validasi"]
        for row in ws_val.iter_rows():
            for sel in row:
                sel.font = font_header_hitam if sel.row == 1 else font_data

    return out.getvalue()

# =====================================================================
# DIALOG POP-UP KONVERTER BSI (100% MUNCUL DI ATAS KANVAS)
# =====================================================================
@st.dialog("📄 Konversi Laporan Keuangan Pdf ke Excel", width="large")
def dialog_konverter():
    pesan_hari_ini = KATA_SEMANGAT_30_HARI[indeks_pesan]
    st.markdown(
        f"""
        <div class="daily-banner">
            <div class="daily-badge">{hari_ini.strftime('%d %B %Y')}</div>
            <p class="daily-quote">“{pesan_hari_ini}”</p>
            <p style="margin-top:1.65rem; font-size:0.8rem; font-style:italic; color:#be123c; opacity:0.85;">
                I love you more than words can say -Repan
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    berkas = st.file_uploader("🌸 Unggah PDF Laporan keuangannya di sini cantiikk", type=["pdf"])

    if berkas is not None:
        with st.spinner("Sebentar yaa sayangkuu, lagi merapikan datanya... 🌸"):
            meta, df_hasil = parse_bsi_pdf(berkas.getvalue())

        if not df_hasil.empty:
            cek = validasi_hasil(meta, df_hasil)
            semua_ok = all(l for _, l, _ in cek)
            if semua_ok:
                st.balloons()
                st.success(f"Berhasil! **{len(df_hasil)} transaksi** rekening **{meta.get('Account', '-')}** 100% cocok 💙")

            k1, k2, k3, k4 = st.columns(4)
            k1.metric("Opening Balance", f"IDR {meta.get('Opening Balance', '0')}")
            k2.metric("Closing Balance", f"IDR {meta.get('Closing Balance', '0')}")
            k3.metric("Total Debit", f"IDR {meta.get('Total Debit Amount', '0')}", f"{meta.get('Total Debit Record', '0')} trx")
            k4.metric("Total Credit", f"IDR {meta.get('Total Credit Amount', '0')}", f"{meta.get('Total Credit Record', '0')} trx")

            with st.expander("🔍 Detail Pemeriksaan Otomatis", expanded=not semua_ok):
                for nama, lulus, rincian in cek:
                    st.write(f"{'✅' if lulus else '❌'} **{nama}**: {rincian}")

            st.dataframe(df_hasil.drop(columns=["Halaman"]), use_container_width=True, height=220)

            excel_bytes = generate_excel(meta, df_hasil, cek)
            st.download_button(
                label="📥 Unduh Hasil Excel (.xlsx)",
                data=excel_bytes,
                file_name=berkas.name.rsplit(".", 1)[0] + ".xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )

# =====================================================================
# KANVAS PADANG BUNGA, BINGKAI FOTO & PEMUTAR AUDIO LOKAL
# =====================================================================
MEADOW_HTML = """
<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,600;1,400;1,600&family=Plus+Jakarta+Sans:wght@300;400;500&display=swap" rel="stylesheet">
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        body, html { margin: 0; padding: 0; width: 100vw; height: 100vh; overflow: hidden; user-select: none; font-family: 'Plus Jakarta Sans', sans-serif; }
        .sky-transition { transition: background 2s cubic-bezier(0.4, 0, 0.2, 1); }
        @keyframes floatSlow { 0%, 100% { transform: translateY(0px) translateX(0px); } 50% { transform: translateY(-10px) translateX(15px); } }
        @keyframes floatPhoto { 0%, 100% { transform: translateY(0px) rotate(-1.5deg); } 50% { transform: translateY(-6px) rotate(-0.8deg); } }
        .cloud-drift { animation: floatSlow 14s ease-in-out infinite; }
        .cloud-drift-delayed { animation: floatSlow 18s ease-in-out 4s infinite; }
        .photo-float { animation: floatPhoto 7s ease-in-out infinite; }
        .lyric-fade { transition: all 0.7s cubic-bezier(0.22, 1, 0.36, 1); }
    </style>
</head>
<body>
    <!-- Pemutar Audio Lokal HTML5 (Presisi & Anti-Blokir) -->
   <audio id="bg-audio"
       src="https://cdn.jsdelivr.net/gh/Repan93/converter-mimah@main/jatuh_hati.mp3"
       loop
       preload="auto"
       crossorigin="anonymous"></audio>

    <div id="sky-container" class="relative w-screen h-screen overflow-hidden sky-transition"
         style="background: linear-gradient(180deg, #7dd3fc 0%, #bae6fd 32%, #fef9c3 78%, #fde68a 100%);">

        <canvas id="starCanvas" class="absolute inset-0 w-full h-full pointer-events-none opacity-0 transition-opacity duration-1000"></canvas>

        <div id="sun-rays" class="absolute -top-24 -right-24 w-[85vw] h-[85vh] pointer-events-none opacity-45 transition-opacity duration-1000"
             style="background: conic-gradient(from 200deg at 80% 15%, transparent 0deg, rgba(255,255,255,0.45) 15deg, transparent 30deg, rgba(255,255,255,0.3) 50deg, transparent 70deg); filter: blur(18px);"></div>

        <div id="celestial-body"
             class="absolute top-12 right-[16%] w-32 h-32 rounded-full transition-all duration-1000 ease-in-out pointer-events-none"
             style="background: radial-gradient(circle, #ffffff 15%, #fef08a 55%, rgba(253,224,71,0) 100%); box-shadow: 0 0 110px 45px rgba(253, 224, 71, 0.55);"></div>

        <div id="clouds" class="absolute inset-0 pointer-events-none opacity-80 transition-opacity duration-1000">
            <div class="cloud-drift absolute top-14 left-[8%] w-72 h-16 bg-white/65 rounded-full blur-xl"></div>
            <div class="cloud-drift-delayed absolute top-28 left-[48%] w-96 h-20 bg-white/50 rounded-full blur-2xl"></div>
            <div class="cloud-drift absolute top-12 right-[12%] w-64 h-14 bg-white/45 rounded-full blur-xl"></div>
        </div>

        <!-- Bingkai Foto Melayang Estetik di Atas Padang Bunga -->
        <div id="photo-card-wrapper"
             class="fixed top-[10%] left-1/2 -translate-x-1/2 z-10 pointer-events-none transition-all duration-1000">
            <div id="photo-frame"
                 class="photo-float p-2.5 pb-4 rounded-3xl bg-white/35 backdrop-blur-md border border-white/65 shadow-[0_20px_50px_rgba(15,23,42,0.16)] transition-all duration-1000">
                <div class="w-[260px] h-[200px] md:w-[320px] md:h-[235px] rounded-2xl overflow-hidden relative">
                    <img id="custom-photo-layer"
                         src="__BG_FOTO__"
                         class="w-full h-full object-cover object-top transition-all duration-1000"
                         style="opacity: 1; filter: brightness(1.03) saturate(1.05);" />
                    <div id="atmosphere-tint"
                         class="absolute inset-0 transition-all duration-1000 pointer-events-none"
                         style="background: linear-gradient(180deg, rgba(186,230,253,0.08) 0%, rgba(254,249,195,0.12) 100%);"></div>
                </div>
                <p id="photo-caption"
                   class="text-center text-xs md:text-sm italic font-semibold text-slate-800 mt-2.5 tracking-wide transition-colors duration-1000"
                   style="font-family:'Cormorant Garamond',serif;">
                    “Always cheering for you, Mimah 💙”
                </p>
            </div>
        </div>

        <svg class="absolute bottom-0 w-full h-[50vh] pointer-events-none" viewBox="0 0 1440 360" preserveAspectRatio="none">
            <defs>
                <linearGradient id="hillGradBack" x1="0" y1="0" x2="0" y2="1">
                    <stop id="hb-stop1" offset="0%" stop-color="#a7f3d0" stop-opacity="0.75"/>
                    <stop id="hb-stop2" offset="100%" stop-color="#6ee7b7" stop-opacity="0.9"/>
                </linearGradient>
                <linearGradient id="hillGradMid" x1="0" y1="0" x2="0" y2="1">
                    <stop id="hm-stop1" offset="0%" stop-color="#4ade80" stop-opacity="0.85"/>
                    <stop id="hm-stop2" offset="100%" stop-color="#16a34a" stop-opacity="0.95"/>
                </linearGradient>
            </defs>
            <path fill="url(#hillGradBack)" d="M0,180 C240,120 420,210 720,170 C1020,130 1240,190 1440,150 L1440,360 L0,360 Z"></path>
            <rect x="0" y="160" width="1440" height="80" fill="white" fill-opacity="0.18" filter="blur(12px)"/>
            <path fill="url(#hillGradMid)" d="M0,220 C320,260 560,170 900,210 C1160,240 1320,195 1440,215 L1440,360 L0,360 Z"></path>
        </svg>

        <canvas id="meadowCanvas" class="absolute inset-0 w-full h-full block cursor-crosshair"></canvas>

        <div class="absolute inset-0 pointer-events-none" style="background: radial-gradient(circle at center, transparent 58%, rgba(0,0,0,0.14) 100%);"></div>

        <!-- Overlay Lirik Lagu — Romantic Blush Glass -->
        <div id="lyrics-overlay"
             class="fixed top-[42%] left-1/2 -translate-x-1/2 -translate-y-1/2 z-20 w-[90%] max-w-2xl px-7 py-7 md:px-10 md:py-8 rounded-[28px] bg-gradient-to-br from-rose-50/75 via-white/65 to-pink-50/70 backdrop-blur-xl border border-white/80 shadow-[0_24px_60px_rgba(225,29,72,0.16),inset_0_1px_0_rgba(255,255,255,0.9)] text-center opacity-0 scale-95 pointer-events-none transition-all duration-700 overflow-hidden">

            <!-- Hiasan tanda kutip lembut -->
            <span class="pointer-events-none select-none absolute -top-3 left-5 text-7xl leading-none text-rose-400/20"
                  style="font-family: Georgia, serif;">“</span>

            <!-- Badge Judul Lagu -->
            <div class="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-white/85 border border-rose-200/90 shadow-sm mb-4">
                <span class="inline-block w-2 h-2 rounded-full bg-rose-400 animate-ping"></span>
                <span id="song-meta" class="text-[11px] uppercase tracking-[0.2em] font-bold text-rose-700">Jatuh Hati — Raisa</span>
            </div>

            <!-- Baris Lirik -->
            <p id="lyric-prev"
               class="lyric-fade text-sm md:text-base font-medium text-rose-950/40 min-h-[1.5rem] transition-all duration-500">...</p>

            <p id="lyric-current"
               class="lyric-fade font-semibold text-xl md:text-[1.75rem] text-rose-950 my-2.5 leading-relaxed tracking-tight min-h-[2.75rem]"
               style="font-family:'Plus Jakarta Sans',sans-serif;">♪ (Spesial untuk Mimah tersayang 💖)</p>

            <p id="lyric-next"
               class="lyric-fade text-sm md:text-base font-medium text-rose-950/45 min-h-[1.5rem] transition-all duration-500">Ada ruang hatiku yang kau temukan</p>

            <!-- Progress Bar Gradasi Rose -->
            <div class="w-56 md:w-64 mx-auto mt-5 h-1.5 bg-rose-200/55 rounded-full overflow-hidden shadow-inner">
                <div id="song-progress"
                     class="h-full bg-gradient-to-r from-rose-400 via-pink-500 to-rose-500 w-0 rounded-full transition-all duration-300"></div>
            </div>
        </div>

        <!-- Watermark Halus di Pojok Kiri Bawah -->
        <!-- Watermark Halus — Romantic Blush Glass -->
        <div class="fixed bottom-5 left-6 z-30 pointer-events-none hidden md:block">
            <span id="watermark-badge"
                  class="inline-flex items-center gap-1.5 px-4 py-2 rounded-full bg-gradient-to-r from-rose-50/80 via-white/75 to-pink-50/80 backdrop-blur-md border border-rose-200/80 text-xs font-semibold text-rose-900 shadow-[0_8px_24px_rgba(225,29,72,0.12)] transition-all duration-700"
                  style="font-family:'Plus Jakarta Sans',sans-serif;">
                💌 Dibuat dengan sepenuh hati 💙
            </span>
        </div>

        <!-- Panel Kontrol Minimalis — Romantic Blush Glass -->
        <div id="control-dock"
             class="fixed bottom-5 left-1/2 -translate-x-1/2 z-30 flex flex-wrap justify-center items-center gap-1.5 px-3 py-2 rounded-full bg-gradient-to-r from-rose-50/80 via-white/75 to-pink-50/80 backdrop-blur-xl border border-white/90 shadow-[0_12px_32px_rgba(225,29,72,0.14),inset_0_1px_0_rgba(255,255,255,0.9)] transition-all duration-700">
            <button onclick="setMood('morning')" id="btn-morning"
                    class="mood-btn px-3.5 py-1.5 rounded-full text-xs font-semibold transition-all duration-300 bg-white text-rose-900 shadow-sm">
                ☀️ Pagi
            </button>
            <button onclick="setMood('sunset')" id="btn-sunset"
                    class="mood-btn px-3.5 py-1.5 rounded-full text-xs font-semibold transition-all duration-300 text-rose-900/75 hover:bg-rose-100/70 hover:text-rose-950">
                🌅 Senja
            </button>
            <button onclick="setMood('night')" id="btn-night"
                    class="mood-btn px-3.5 py-1.5 rounded-full text-xs font-semibold transition-all duration-300 text-rose-900/75 hover:bg-rose-100/70 hover:text-rose-950">
                🌙 Malam
            </button>
            <div class="w-px h-4 bg-rose-300/60 mx-1"></div>
            <button onclick="toggleSong()" id="btn-song"
                    class="px-4 py-1.5 rounded-full text-xs font-semibold text-white bg-gradient-to-r from-rose-400 to-pink-500 hover:from-rose-500 hover:to-pink-600 transition-all duration-300 active:scale-95 shadow-[0_6px_16px_rgba(244,63,94,0.3)]">
                🎵 Jatuh Hati
            </button>
        </div>
    </div>

    <script>
        const songConfig = {
            lyrics: __LIRIK_JSON__
        };

        const bgAudio = document.getElementById('bg-audio');
        const btnSong = document.getElementById('btn-song');
        const lyricsOverlay = document.getElementById('lyrics-overlay');
        const photoWrapper = document.getElementById('photo-card-wrapper');
        const songMeta = document.getElementById('song-meta');
        const lyricPrev = document.getElementById('lyric-prev');
        const lyricCurrent = document.getElementById('lyric-current');
        const lyricNext = document.getElementById('lyric-next');
        const songProgress = document.getElementById('song-progress');

        let isPlaying = false;
        let currentLyricIndex = -1;

        // Sinkronisasi 100% mengikuti posisi detik asli file MP3
        bgAudio.addEventListener('timeupdate', () => {
            const t = bgAudio.currentTime;
            const dur = bgAudio.duration || 215;

            songProgress.style.width = `${Math.min(100, (t / dur) * 100)}%`;

            let activeIdx = 0;
            for (let i = 0; i < songConfig.lyrics.length; i++) {
                if (t >= songConfig.lyrics[i].time) activeIdx = i;
                else break;
            }

            if (activeIdx !== currentLyricIndex) {
                currentLyricIndex = activeIdx;
                lyricPrev.textContent = activeIdx > 0 ? songConfig.lyrics[activeIdx - 1].text : "";
                lyricCurrent.textContent = songConfig.lyrics[activeIdx].text;
                lyricNext.textContent = activeIdx < songConfig.lyrics.length - 1 ? songConfig.lyrics[activeIdx + 1].text : "♪";
            }
        });

        function toggleSong() {
            if (!isPlaying) {
                bgAudio.play().then(() => {
                    isPlaying = true;
                    btnSong.innerHTML = '⏸️ Jeda';
                    lyricsOverlay.classList.remove('opacity-0', 'scale-95');
                    lyricsOverlay.classList.add('opacity-100', 'scale-100');
                    if (photoWrapper) photoWrapper.style.opacity = '0.15';
                }).catch((err) => {
                    console.error("Audio error:", err);
                    alert("Error audio: " + err.name + " - " + err.message);
                });
            } else {
                bgAudio.pause();
                isPlaying = false;
                btnSong.innerHTML = '🎵 Jatuh Hati';
                lyricsOverlay.classList.add('opacity-0', 'scale-95');
                lyricsOverlay.classList.remove('opacity-100', 'scale-100');
                if (photoWrapper) photoWrapper.style.opacity = '1';
            }
        }

        const canvas = document.getElementById('meadowCanvas'), ctx = canvas.getContext('2d');
        const starCanvas = document.getElementById('starCanvas'), starCtx = starCanvas.getContext('2d');
        let width, height, grasses = [], flowers = [], petals = [], fireflies = [], butterflies = [], stars = [];
        let currentMood = 'morning';
        const flowerPalettes = [
            { petal: '#fb7185', inner: '#fda4af', center: '#fef08a', type: 'rose' },
            { petal: '#ffffff', inner: '#f1f5f9', center: '#facc15', type: 'daisy' },
            { petal: '#c084fc', inner: '#a855f7', center: '#fae8ff', type: 'lavender' },
            { petal: '#fbbf24', inner: '#f59e0b', center: '#78350f', type: 'daisy' },
            { petal: '#60a5fa', inner: '#3b82f6', center: '#fef9c3', type: 'tulip' },
            { petal: '#f472b6', inner: '#ec4899', center: '#fff1f2', type: 'tulip' }
        ];

        function resize() {
            width = canvas.width = starCanvas.width = window.innerWidth;
            height = canvas.height = starCanvas.height = window.innerHeight;
            if (height < 100) return;
            stars = Array.from({ length: 110 }, () => ({ x: Math.random() * width, y: Math.random() * height * 0.6, r: Math.random() * 1.6 + 0.4, phase: Math.random() * 6.28 }));
            grasses = Array.from({ length: Math.floor(width / 4) }, (_, i) => new Grass(Math.random() * width, i % 3));
            flowers = Array.from({ length: Math.floor(width / 14) }, () => new Flower(Math.random() * width)).sort((a, b) => a.depth - b.depth);
            petals = Array.from({ length: 28 }, () => new FloatingPetal());
            fireflies = Array.from({ length: 40 }, () => new Firefly());
            butterflies = Array.from({ length: 8 }, () => new Butterfly());
        }

        class Grass {
            constructor(x, layer) {
                this.x = x; this.layer = layer;
                const scale = 0.55 + layer * 0.28;
                this.height = ((height * 0.13) + Math.random() * (height * 0.17)) * scale;
                this.width = 1.8 + layer * 1.4; this.speed = 0.014 + Math.random() * 0.014; this.offset = Math.random() * 6.28;
                const greens = [['#6ee7b7', '#34d399'], ['#22c55e', '#16a34a'], ['#15803d', '#14532d']];
                this.color = greens[layer][Math.floor(Math.random() * 2)];
            }
            draw(time) {
                const wave = Math.sin(time * this.speed + this.offset) * (0.14 + this.layer * 0.03);
                const tipX = this.x + Math.sin(wave) * this.height, tipY = height - Math.cos(wave) * this.height;
                ctx.beginPath(); ctx.moveTo(this.x - this.width / 2, height);
                ctx.quadraticCurveTo(this.x, height - this.height * 0.55, tipX, tipY);
                ctx.quadraticCurveTo(this.x + this.width * 0.55, height - this.height * 0.55, this.x + this.width / 2, height);
                ctx.fillStyle = currentMood === 'night' ? '#064e3b' : (currentMood === 'sunset' ? '#3f6212' : this.color);
                ctx.fill();
            }
        }

        class Flower {
            constructor(x, customHeight = null, scaleTarget = 1, depth = null) {
                this.x = x; this.depth = depth !== null ? depth : Math.random();
                const ds = 0.55 + this.depth * 0.65;
                this.stemHeight = customHeight || ((height * 0.14) + Math.random() * (height * 0.22)) * ds;
                this.palette = flowerPalettes[Math.floor(Math.random() * flowerPalettes.length)];
                this.size = (7 + Math.random() * 8) * ds; this.scale = scaleTarget; this.targetScale = 1;
                this.speed = 0.011 + Math.random() * 0.011; this.offset = Math.random() * 6.28;
            }
            draw(time) {
                if (this.scale < this.targetScale) this.scale += (this.targetScale - this.scale) * 0.09;
                const angle = Math.sin(time * this.speed + this.offset) * (0.12 + this.depth * 0.06);
                const headX = this.x + Math.sin(angle) * this.stemHeight, headY = height - Math.cos(angle) * this.stemHeight;
                ctx.beginPath(); ctx.moveTo(this.x, height); ctx.quadraticCurveTo(this.x, height - this.stemHeight * 0.5, headX, headY);
                ctx.strokeStyle = currentMood === 'night' ? '#064e3b' : '#15803d'; ctx.lineWidth = 1.4 + this.depth * 1.4; ctx.stroke();
                ctx.save(); ctx.translate(headX, headY); ctx.scale(this.scale, this.scale);
                for (let i = 0; i < 6; i++) {
                    ctx.rotate(Math.PI / 3); ctx.beginPath();
                    ctx.ellipse(0, -this.size * 0.7, this.size * 0.36, this.size * 0.75, 0, 0, 6.28);
                    ctx.fillStyle = this.palette.petal; ctx.fill();
                }
                ctx.beginPath(); ctx.arc(0, 0, this.size * 0.38, 0, 6.28); ctx.fillStyle = this.palette.center; ctx.fill();
                ctx.restore();
            }
        }

        class Butterfly {
            constructor() {
                this.x = Math.random() * width; this.y = height * 0.5 + Math.random() * height * 0.35;
                this.vx = (Math.random() - 0.5) * 1.5; this.vy = (Math.random() - 0.5) * 0.8; this.phase = Math.random() * 6.28;
                this.color = ['#fde047', '#f472b6', '#60a5fa', '#ffffff'][Math.floor(Math.random() * 4)]; this.size = 7;
            }
            update(t) {
                this.phase += 0.22; this.x += this.vx + Math.sin(t * 0.02) * 0.7; this.y += this.vy + Math.cos(t * 0.03) * 0.5;
                if (this.x < -20) this.x = width + 20; if (this.x > width + 20) this.x = -20;
            }
            draw() {
                if (currentMood === 'night') return;
                const flap = Math.abs(Math.sin(this.phase));
                ctx.save(); ctx.translate(this.x, this.y); ctx.fillStyle = this.color; ctx.globalAlpha = 0.88;
                ctx.beginPath(); ctx.ellipse(-4 * flap, 0, this.size * flap, 5, -0.4, 0, 6.28); ctx.fill();
                ctx.beginPath(); ctx.ellipse(4 * flap, 0, this.size * flap, 5, 0.4, 0, 6.28); ctx.fill();
                ctx.restore();
            }
        }

        class FloatingPetal {
            constructor(x = null, y = null) { this.x = x !== null ? x : Math.random() * width; this.y = y !== null ? y : Math.random() * height; this.sx = 0.7 + Math.random(); this.sy = 0.3 + Math.random() * 0.6; this.rot = Math.random() * 6.28; this.color = ['#fecdd3', '#fbcfe8', '#fef08a', '#ffffff'][Math.floor(Math.random() * 4)]; }
            update() { this.x += this.sx; this.y += this.sy; this.rot += 0.03; if (this.x > width || this.y > height) { this.x = -10; this.y = Math.random() * height * 0.6; } }
            draw() { ctx.save(); ctx.translate(this.x, this.y); ctx.rotate(this.rot); ctx.beginPath(); ctx.ellipse(0, 0, 5, 2.5, 0, 0, 6.28); ctx.fillStyle = this.color; ctx.globalAlpha = 0.8; ctx.fill(); ctx.restore(); }
        }

        class Firefly {
            constructor() { this.x = Math.random() * width; this.y = height * 0.45 + Math.random() * height * 0.5; this.phase = Math.random() * 6.28; }
            update(t) { this.x += Math.sin(t * 0.012 + this.phase) * 0.4; this.y += Math.cos(t * 0.012 + this.phase) * 0.4; }
            draw(t) {
                if (currentMood !== 'night') return;
                const g = (Math.sin(t * 0.045 + this.phase) + 1) / 2;
                ctx.beginPath(); ctx.arc(this.x, this.y, 6, 0, 6.28); ctx.fillStyle = `rgba(253, 224, 71, ${g * 0.35})`; ctx.fill();
                ctx.beginPath(); ctx.arc(this.x, this.y, 2, 0, 6.28); ctx.fillStyle = `rgba(254, 249, 195, ${0.5 + g * 0.5})`; ctx.fill();
            }
        }

        canvas.addEventListener('click', (e) => {
            for (let i = 0; i < 4; i++) {
                const offsetX = (Math.random() - 0.5) * 65;
                const customH = Math.max(height * 0.12, Math.min(height * 0.42, height - e.clientY + (Math.random() * 35 - 15)));
                flowers.push(new Flower(e.clientX + offsetX, customH, 0.01, 0.7 + Math.random() * 0.3));
            }
            for (let i = 0; i < 5; i++) {
                petals.push(new FloatingPetal(e.clientX + (Math.random() - 0.5) * 30, e.clientY));
                if (petals.length > 55) petals.shift();
            }
            flowers.sort((a, b) => a.depth - b.depth);
        });

        let time = 0;
        function animate() {
            ctx.clearRect(0, 0, width, height); time++;
            if (currentMood === 'night') {
                starCtx.clearRect(0, 0, width, height);
                stars.forEach(s => {
                    const a = 0.3 + ((Math.sin(time * 0.03 + s.phase) + 1) / 2) * 0.7;
                    starCtx.beginPath(); starCtx.arc(s.x, s.y, s.r, 0, 6.28); starCtx.fillStyle = `rgba(255,255,255,${a})`; starCtx.fill();
                });
            }
            grasses.forEach(g => g.draw(time));
            flowers.forEach(f => f.draw(time));
            petals.forEach(p => { p.update(); p.draw(); });
            butterflies.forEach(b => { b.update(time); b.draw(); });
            fireflies.forEach(ff => { ff.update(time); ff.draw(time); });
            requestAnimationFrame(animate);
        }

        function setMood(mood) {
            currentMood = mood;
            const sky = document.getElementById('sky-container');
            const frame = document.getElementById('photo-frame');
            const photo = document.getElementById('custom-photo-layer');
            const tint = document.getElementById('atmosphere-tint');
            const caption = document.getElementById('photo-caption');
            const sun = document.getElementById('celestial-body');
            const starEl = document.getElementById('starCanvas');

            document.querySelectorAll('.mood-btn').forEach(b => b.classList.remove('bg-white/90', 'shadow-sm'));
            document.getElementById('btn-' + mood).classList.add('bg-white/90', 'shadow-sm');

            if (mood === 'morning') {
                sky.style.background = 'linear-gradient(180deg, #7dd3fc 0%, #bae6fd 32%, #fef9c3 78%, #fde68a 100%)';
                frame.style.background = 'rgba(255, 255, 255, 0.35)';
                frame.style.borderColor = 'rgba(255, 255, 255, 0.65)';
                frame.style.boxShadow = '0 20px 50px rgba(15, 23, 42, 0.16)';
                photo.style.opacity = '1';
                photo.style.filter = 'brightness(1.03) saturate(1.05)';
                tint.style.background = 'linear-gradient(180deg, rgba(186,230,253,0.08) 0%, rgba(254,249,195,0.12) 100%)';
                caption.style.color = '#1e293b';

                lyricsOverlay.style.background = 'linear-gradient(135deg, rgba(255,241,242,0.78), rgba(255,255,255,0.68), rgba(253,242,248,0.75))';
                lyricsOverlay.style.borderColor = 'rgba(255,255,255,0.85)';
                lyricCurrent.style.color = '#4c0519';
                lyricPrev.style.color = 'rgba(76,5,25,0.42)';
                lyricNext.style.color = 'rgba(76,5,25,0.48)';
                songMeta.style.color = '#be123c';

                sun.style.top = '3rem'; sun.style.right = '16%'; sun.style.boxShadow = '0 0 110px 45px rgba(253, 224, 71, 0.55)';
                starEl.style.opacity = '0';
            } else if (mood === 'sunset') {
                sky.style.background = 'linear-gradient(180deg, #1e1b4b 0%, #831843 32%, #ea580c 68%, #fde047 100%)';
                frame.style.background = 'rgba(255, 247, 237, 0.25)';
                frame.style.borderColor = 'rgba(254, 215, 170, 0.55)';
                frame.style.boxShadow = '0 20px 50px rgba(124, 45, 18, 0.32)';
                photo.style.opacity = '1';
                photo.style.filter = 'brightness(0.98) saturate(1.12) sepia(0.12)';
                tint.style.background = 'linear-gradient(180deg, rgba(251,146,60,0.12) 0%, rgba(253,224,71,0.15) 100%)';
                caption.style.color = '#fffbeb';

                lyricsOverlay.style.background = 'linear-gradient(135deg, rgba(131,24,67,0.42), rgba(255,241,242,0.18))';
                lyricsOverlay.style.borderColor = 'rgba(254,205,211,0.45)';
                lyricCurrent.style.color = '#fff1f2';
                lyricPrev.style.color = 'rgba(255,228,230,0.55)';
                lyricNext.style.color = 'rgba(255,228,230,0.62)';audio
                songMeta.style.color = '#9f1239';

                sun.style.top = '44%'; sun.style.right = '46%'; sun.style.boxShadow = '0 0 130px 60px rgba(251, 146, 60, 0.7)';
                starEl.style.opacity = '0.25';
            } else {
                sky.style.background = 'linear-gradient(180deg, #020617 0%, #0f172a 48%, #1e1b4b 100%)';
                frame.style.background = 'rgba(255, 255, 255, 0.14)';
                frame.style.borderColor = 'rgba(226, 232, 240, 0.42)';
                frame.style.boxShadow = '0 0 45px rgba(254, 249, 195, 0.16), 0 20px 50px rgba(0, 0, 0, 0.55)';
                photo.style.opacity = '0.96';
                photo.style.filter = 'brightness(0.92) contrast(1.04) saturate(0.95)';
                tint.style.background = 'linear-gradient(180deg, rgba(30,58,138,0.14) 0%, rgba(15,23,42,0.18) 100%)';
                caption.style.color = '#f8fafc';

                lyricsOverlay.style.background = 'linear-gradient(135deg, rgba(30,27,75,0.55), rgba(131,24,67,0.28))';
                lyricsOverlay.style.borderColor = 'rgba(254,205,211,0.35)';
                lyricCurrent.style.color = '#fff1f2';
                lyricPrev.style.color = 'rgba(255,228,230,0.48)';
                lyricNext.style.color = 'rgba(255,228,230,0.56)';
                songMeta.style.color = '#be123c';

                sun.style.top = '4.5rem'; sun.style.right = '18%'; sun.style.boxShadow = '0 0 80px 25px rgba(248, 250, 252, 0.35)';
                starEl.style.opacity = '1';
            }
        }
        window.addEventListener('resize', resize);
        setTimeout(() => { resize(); animate(); }, 80);
    </script>
</body>
</html>
"""

components.html(
    MEADOW_HTML
        .replace("__BG_FOTO__", BG_FOTO_URI)
      
        .replace("__LIRIK_JSON__", LIRIK_JSON),
    height=850
)

# =====================================================================
# TOMBOL NATIVE MEMBUKA POP-UP DIALOG KONVERTER BSI
# =====================================================================
if st.button("📄 Convert"):
    dialog_konverter()
