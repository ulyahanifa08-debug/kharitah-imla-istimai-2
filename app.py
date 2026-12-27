import json
import os
import pandas as pd
import requests
import streamlit as st
import streamlit.components.v1 as components
from google import genai
from google.genai import types

# ==========================================
# KONFIGURASI HALAMAN & GAYA (PASTEL MINT)
# ==========================================
st.set_page_config(
    page_title="خريطة الإملاء — الألف اللينة (الاستماعي)",
    page_icon="🎧",
    layout="centered",
)

st.markdown(
    """
    <style>
    .stApp { background-color: #f6faf8; }
    .hero-card {
        background: #ffffff;
        border: 1.5px solid #cde7dc;
        border-radius: 14px;
        padding: 18px 22px;
        margin-bottom: 14px;
    }
    .rtl-box {
        direction: rtl;
        text-align: right;
        font-size: 1.3rem;
        line-height: 2.0;
        background-color: #ffffff;
        border: 1.5px solid #b8e0d2;
        border-radius: 12px;
        padding: 16px 20px;
        margin: 10px 0 14px 0;
        color: #1c3831;
    }
    .stTextArea textarea, .stTextInput input {
        direction: rtl;
        text-align: right;
        font-size: 1.2rem !important;
    }
    .hint-bar {
        background-color: #e8f5ef;
        border-left: 4px solid #3d8b74;
        padding: 10px 14px;
        border-radius: 6px;
        font-size: 0.94rem;
        color: #1c3831;
        margin-bottom: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# BANK SOAL ISTIMA'I (BAB 2 - 3 MUSTAWA)
# ==========================================
SOAL_ISTIMAI = {
    "المستوى ١ — المبتدئ (مفردات)": {
        "audio_local": "audio/istimai_bab2_lvl1.mp3",
        "audio_secret": "AUDIO_URL_BAB2_LVL1",
        "jeda": 12,
        "target": "خَطَا — سَمَا — رَمَى — مَشَى — عَصًا — فَتًى — عَلَا — سَعَى — إِلَى — عَلَى",
        "tts": "خَطَا. سَمَا. رَمَى. مَشَى. عَصًا. فَتًى. عَلَا. سَعَى. إِلَى. عَلَى.",
        "deskripsi": "10 kosakata dasar (tsulatsi & huruf). Dengarkan audio, lalu tulis tanpa melihat teks.",
    },
    "المستوى ٢ — المتوسط (جمل)": {
        "audio_local": "audio/istimai_bab2_lvl2.mp3",
        "audio_secret": "AUDIO_URL_BAB2_LVL2",
        "jeda": 16,
        "target": (
            "أَعْطَى الْمُعَلِّمُ هَدَايَا لِلْمُتَفَوِّقِينَ. "
            "تَوَلَّى الْقَائِدُ الْمَسْئُولِيَّةَ حَتَّى تَحَقَّقَ النَّجَاحُ. "
            "اِسْتَدْعَى الْبَاحِثُ الْمُشَارِكِينَ إِلَى الْجَلْسَةِ. "
            "اِسْتَحْيَا الطَّالِبُ مِنَ التَّأَخُّرِ عَنِ الْمَوْعِدِ. "
            "زَارَ مُوسَى وَعِيسَى الْمُسْتَشْفَى لِلْعِلَاجِ. "
            "نَظَرَتْ زَيْنَبُ فِي الْمَرَايَا قَبْلَ السَّفَرِ إِلَى كَنَدَا."
        ),
        "tts": (
            "أَعْطَى الْمُعَلِّمُ هَدَايَا لِلْمُتَفَوِّقِينَ. "
            "تَوَلَّى الْقَائِدُ الْمَسْئُولِيَّةَ حَتَّى تَحَقَّقَ النَّجَاحُ. "
            "اِسْتَدْعَى الْبَاحِثُ الْمُشَارِكِينَ إِلَى الْجَلْسَةِ. "
            "اِسْتَحْيَا الطَّالِبُ مِنَ التَّأَخُّرِ عَنِ الْمَوْعِدِ. "
            "زَارَ مُوسَى وَعِيسَى الْمُسْتَشْفَى لِلْعِلَاجِ. "
            "نَظَرَتْ زَيْنَبُ فِي الْمَرَايَا قَبْلَ السَّفَرِ إِلَى كَنَدَا."
        ),
        "deskripsi": "Kalimat pendek berfokus pada > 3 huruf, pengecualian setelah ي, dan nama masyhur.",
    },
    "المستوى ٣ — المتقدم (فقرة أكاديمية)": {
        "audio_local": "audio/istimai_bab2_lvl3.mp3",
        "audio_secret": "AUDIO_URL_BAB2_LVL3",
        "jeda": 20,
        "target": (
            "تُعَدُّ الْأَلِفُ اللَّيِّنَةُ فِي أَوَاخِرِ الْكَلِمَاتِ مِنْ مَبَاحِثِ الْإِمْلَاءِ الَّتِي تَسْتَدْعِي دِقَّةً فِي التَّمْيِيزِ بَيْنَ الْأَصْلِ الصَّرْفِيِّ وَالرَّسْمِ الْخَطِّيِّ، "
            "إِذْ يَسْعَى الْبَاحِثُ إِلَى تَحْقِيقِ الِاتِّسَاقِ الْكِتَابِيِّ فِي نُصُوصِهِ الْعِلْمِيَّةِ. "
            "وَقَدْ يَظْهَرُ التَّبَايُنُ بَيْنَ الْأَعْلَامِ وَالْأَفْعَالِ فِي سِيَاقَاتٍ مِثْلَ يَحْيَى وَيَحْيَا، "
            "كَمَا يَتَجَلَّى أَثَرُ السَّبْقِ بِالْيَاءِ فِي أَلْفَاظٍ مِثْلَ هَدَايَا وَمَرَايَا وَالدُّنْيَا، "
            "فَضْلًا عَنِ الْحُرُوفِ وَالْأَسْمَاءِ الْأَعْجَمِيَّةِ كَمُوسَى وَعِيسَى حَتَّى تَبْقَى الذِّكْرَى الْعِلْمِيَّةُ وَاضِحَةً بِلَا لَبْسٍ."
        ),
        "tts": (
            "تُعَدُّ الْأَلِفُ اللَّيِّنَةُ فِي أَوَاخِرِ الْكَلِمَاتِ مِنْ مَبَاحِثِ الْإِمْلَاءِ الَّتِي تَسْتَدْعِي دِقَّةً فِي التَّمْيِيزِ بَيْنَ الْأَصْلِ الصَّرْفِيِّ وَالرَّسْمِ الْخَطِّيِّ، "
            "إِذْ يَسْعَى الْبَاحِثُ إِلَى تَحْقِيقِ الِاتِّسَاقِ الْكِتَابِيِّ فِي نُصُوصِهِ الْعِلْمِيَّةِ. "
            "وَقَدْ يَظْهَرُ التَّبَايُنُ بَيْنَ الْأَعْلَامِ وَالْأَفْعَالِ فِي سِيَاقَاتٍ مِثْلَ يَحْيَى وَيَحْيَا، "
            "كَمَا يَتَجَلَّى أَثَرُ السَّبْقِ بِالْيَاءِ فِي أَلْفَاظٍ مِثْلَ هَدَايَا وَمَرَايَا وَالدُّنْيَا، "
            "فَضْلًا عَنِ الْحُرُوفِ وَالْأَسْمَاءِ الْأَعْجَمِيَّةِ كَمُوسَى وَعِيسَى حَتَّى تَبْقَى الذِّكْرَى الْعِلْمِيَّةُ وَاضِحَةً بِلَا لَبْسٍ."
        ),
        "deskripsi": "Paragraf akademik dengan kontras يحيى vs يحيا, هدايا, مرايا, دنيا, dan مستشفى.",
    },
}


def get_secret(key: str, default: str = "") -> str:
    try:
        return st.secrets[key]
    except Exception:
        return os.environ.get(key, default)


def render_audio_section(soal: dict) -> None:
    audio_url = get_secret(soal["audio_secret"], "").strip()
    local_path = soal["audio_local"]

    st.markdown("#### 🔊 Audio Dikte (الإملاء الاستماعي)")
    if audio_url:
        st.audio(audio_url)
        return
    if os.path.exists(local_path):
        st.audio(local_path)
        return

    st.info("Audio MP3 belum tersedia untuk level ini — gunakan pemutar TTS cadangan di bawah (boleh menulis tanpa harakat).")
    tts_json = json.dumps(soal["tts"], ensure_ascii=False)
    components.html(
        f"""
        <div style="display:flex;gap:8px;align-items:center;font-family:sans-serif;">
          <button onclick="playAr()" style="padding:8px 16px;border-radius:8px;border:none;background:#2f7d67;color:#fff;font-weight:600;cursor:pointer;">
            ▶️ Putar Audio (0.85x)
          </button>
          <button onclick="stopAr()" style="padding:8px 16px;border-radius:8px;border:1px solid #b8d5ca;background:#fff;color:#1c3831;cursor:pointer;">
            ⏹ Stop
          </button>
        </div>
        <script>
          function playAr() {{
            window.speechSynthesis.cancel();
            const utter = new SpeechSynthesisUtterance({tts_json});
            utter.lang = "ar-SA";
            utter.rate = 0.85;
            window.speechSynthesis.speak(utter);
          }}
          function stopAr() {{
            window.speechSynthesis.cancel();
          }}
        </script>
        """,
        height=48,
    )


def nilai_gemini(target: str, jawaban: str, mustawa: str) -> dict:
    api_key = get_secret("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY belum diatur di Secrets.")

    client = genai.Client(api_key=api_key)
    prompt = f"""
Nilai jawaban *Imla' Istima'i* mahasiswa pada BAB 2: الألف اللينة في أواخر الكلمات ({mustawa}).
Fokus utama pada ketepatan الألف اللينة (ا vs ى), ejaan huruf, dan tanda baca inti. Harakat opsional.

TARGET:
{target}

JAWABAN:
{jawaban}

Balas HANYA JSON valid:
{{
  "skor": 0,
  "ringkasan": "ringkasan singkat bahasa Indonesia",
  "kesalahan": [
    {{"ditulis": "...", "seharusnya": "...", "penjelasan": "..."}}
  ],
  "catatan_arab": "تشجيع قصير"
}}
"""
    res = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.2,
        ),
    )
    return json.loads(res.text)


def simpan_gsheet(payload: dict) -> tuple[bool, str]:
    url = get_secret("GSHEET_WEBHOOK_URL")
    token = get_secret("GSHEET_TOKEN")
    if not url:
        return False, "GSHEET_WEBHOOK_URL belum diatur."
    try:
        r = requests.post(url, json={**payload, "token": token}, timeout=15)
        if r.status_code == 200:
            return True, "Tersimpan ke sheet kharitah-imla-istimai-2."
        return False, f"Gagal simpan (HTTP {r.status_code})."
    except Exception as e:
        return False, f"Error koneksi: {e}"


def muat_gsheet() -> tuple[bool, pd.DataFrame | str]:
    url = get_secret("GSHEET_WEBHOOK_URL")
    token = get_secret("GSHEET_TOKEN")
    if not url:
        return False, "GSHEET_WEBHOOK_URL belum diatur."
    try:
        r = requests.get(url, params={"token": token}, timeout=15)
        if r.status_code != 200:
            return False, f"Gagal muat (HTTP {r.status_code})."
        data = r.json()
        if not data.get("ok"):
            return False, data.get("error", "Respons tidak valid.")
        rows = data.get("rows", [])
        return True, pd.DataFrame(rows) if rows else pd.DataFrame()
    except Exception as e:
        return False, f"Error koneksi: {e}"


# ==========================================
# HEADER & NAVIGASI
# ==========================================
st.markdown(
    """
    <div class="hero-card">
      <div style="font-size:1.75rem;font-weight:700;color:#18332c;direction:rtl;text-align:right;">خَرِيطَةُ الْإِمْلَاءِ</div>
      <div style="font-size:1.05rem;color:#3d6b5e;margin-top:4px;">الباب الثاني: الألف اللينة — الإملاء الاستماعي (Latihan Mandiri)</div>
    </div>
    """,
    unsafe_allow_html=True,
)

tab_latihan, tab_admin = st.tabs(["🎧 Latihan", "🔐 Admin"])

with tab_latihan:
    st.markdown(
        '<div class="hint-bar"><strong>Tips:</strong> Matikan <em>autocorrect</em> di keyboard sebelum mengetik. Tidak perlu mengisi nama atau NIM.</div>',
        unsafe_allow_html=True,
    )

    mustawa = st.selectbox("Pilih Mustawa:", list(SOAL_ISTIMAI.keys()))
    soal = SOAL_ISTIMAI[mustawa]
    st.caption(f"{soal['deskripsi']} · Jeda tulis anjuran: ~{soal['jeda']} detik.")

    render_audio_section(soal)

    with st.form("form_istimai_bab2"):
        jawaban = st.text_area("اكتب ما سمعت هنا / Jawabanmu:", height=175, placeholder="اكتب هنا...")
        kirim = st.form_submit_button("✅ Kirim & Nilai", type="primary", use_container_width=True)

    if kirim:
        if not jawaban.strip():
            st.warning("Silakan tulis hasil simakanmu terlebih dahulu.")
        else:
            with st.spinner("Menilai jawaban..."):
                try:
                    hasil = nilai_gemini(soal["target"], jawaban.strip(), mustawa)
                    skor = int(hasil.get("skor", 0))
                    st.success(f"Skor: **{skor} / 100**")
                    st.write(hasil.get("ringkasan", ""))

                    kesalahan = hasil.get("kesalahan", [])
                    if kesalahan:
                        st.markdown("#### 🔍 Koreksi الألف اللينة")
                        for item in kesalahan:
                            st.markdown(
                                f"- `{item.get('ditulis', '-')}` → **`{item.get('seharusnya', '-')}`** — _{item.get('penjelasan', '')}_"
                            )
                    else:
                        st.balloons()
                        st.write("ما شاء الله! Penulisan sudah tepat.")

                    if hasil.get("catatan_arab"):
                        st.markdown(f'<div class="rtl-box" style="text-align:center;">{hasil["catatan_arab"]}</div>', unsafe_allow_html=True)

                    with st.expander("📖 Kunci Teks Target"):
                        st.markdown(f'<div class="rtl-box">{soal["target"]}</div>', unsafe_allow_html=True)

                    ok, msg = simpan_gsheet(
                        {
                            "jenis": "Imla Istimai - Bab 2 (Alif Layyinah)",
                            "mustawa": mustawa,
                            "skor": skor,
                            "jawaban": jawaban.strip(),
                            "ringkasan": hasil.get("ringkasan", ""),
                        }
                    )
                    st.caption(f"{'📁' if ok else 'ℹ️'} {msg}")
                except Exception as e:
                    st.error(f"Gagal menilai: {e}")

with tab_admin:
    st.markdown("### Rekap Jawaban & Persentase")
    expected_pass = get_secret("ADMIN_PASSWORD", get_secret("GSHEET_TOKEN", "kharitah-imla-istimai-2"))
    pwd = st.text_input("Password Admin:", type="password")

    if pwd == expected_pass:
        if st.button("🔄 Refresh Data"):
            st.session_state.pop("df_istimai_bab2", None)

        if "df_istimai_bab2" not in st.session_state:
            with st.spinner("Mengambil data..."):
                ok, res = muat_gsheet()
                if ok:
                    st.session_state.df_istimai_bab2 = res
                else:
                    st.error(res)

        df = st.session_state.get("df_istimai_bab2")
        if df is not None and not df.empty:
            view = df.copy()
            view["Skor"] = pd.to_numeric(view["Skor"], errors="coerce").fillna(0)
            pilihan = st.selectbox("Filter Mustawa:", ["Semua"] + sorted(view["Mustawa"].dropna().unique().tolist()))
            if pilihan != "Semua":
                view = view[view["Mustawa"] == pilihan]

            benar_pct = view["Skor"].mean()
            salah_pct = max(0.0, 100.0 - benar_pct)

            k1, k2, k3 = st.columns(3)
            k1.metric("Jumlah Masuk", len(view))
            k2.metric("Rata-rata Benar", f"{benar_pct:.1f}%")
            k3.metric("Rata-rata Salah", f"{salah_pct:.1f}%")

            st.dataframe(view, use_container_width=True)
            st.download_button(
                "📥 Download CSV",
                data=view.to_csv(index=False).encode("utf-8-sig"),
                file_name="kharitah-imla-istimai-2.csv",
                mime="text/csv",
                use_container_width=True,
            )
        elif df is not None:
            st.info("Belum ada data di sheet `kharitah-imla-istimai-2`.")
    elif pwd:
        st.error("Password salah.")
