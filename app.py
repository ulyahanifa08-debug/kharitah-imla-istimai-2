import json
import os
import pandas as pd
import requests
import streamlit as st
import streamlit.components.v1 as components
from google import genai
from google.genai import types

# ==========================================
# KONFIGURASI HALAMAN & CSS (PASTEL MINT)
# ==========================================
st.set_page_config(
    page_title="خريطة الإملاء — الألف اللينة (الاستماعي)",
    page_icon="🎧",
    layout="centered",
)

st.markdown(
    """
    <style>
    .stApp {
        background-color: #f6faf8;
    }
    .rtl-box {
        direction: rtl;
        text-align: right;
        font-size: 1.35rem;
        line-height: 2.0;
        background-color: #ffffff;
        border: 2px solid #b8e0d2;
        border-radius: 12px;
        padding: 18px 22px;
        margin-bottom: 16px;
        color: #1f3b34;
    }
    .stTextArea textarea, .stTextInput input {
        direction: rtl;
        text-align: right;
        font-size: 1.25rem !important;
    }
    .note-box {
        background-color: #e8f5ef;
        border-left: 4px solid #3d8b74;
        padding: 12px 16px;
        border-radius: 6px;
        font-size: 0.95rem;
        color: #1f3b34;
        margin-bottom: 16px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# BANK SOAL ISTIMA'I (3 MUSTAWA - BAB 2)
# ==========================================
SOAL_ISTIMAI = {
    "المستوى ١ — المبتدئ (مفردات)": {
        "audio_local": "audio/istimai_bab2_lvl1.mp3",
        "audio_secret_key": "AUDIO_URL_BAB2_LVL1",
        "jeda_detik": 12,
        "target": "خَطَا — سَمَا — رَمَى — مَشَى — عَصًا — فَتًى — عَلَا — سَعَى — إِلَى — عَلَى",
        "tts_text": "خَطَا. سَمَا. رَمَى. مَشَى. عَصًا. فَتًى. عَلَا. سَعَى. إِلَى. عَلَى.",
        "petunjuk": "Dengarkan audio (3× bacaan tiap kata), lalu tulis hasilnya di kolom jawaban tanpa melihat teks.",
    },
    "المستوى ٢ — المتوسط (جمل)": {
        "audio_local": "audio/istimai_bab2_lvl2.mp3",
        "audio_secret_key": "AUDIO_URL_BAB2_LVL2",
        "jeda_detik": 16,
        "target": (
            "أَعْطَى الْمُعَلِّمُ هَدَايَا لِلْمُتَفَوِّقِينَ. "
            "تَوَلَّى الْقَائِدُ الْمَسْئُولِيَّةَ حَتَّى تَحَقَّقَ النَّجَاحُ. "
            "اِسْتَدْعَى الْبَاحِثُ الْمُشَارِكِينَ إِلَى الْجَلْسَةِ. "
            "اِسْتَحْيَا الطَّالِبُ مِنَ التَّأَخُّرِ عَنِ الْمَوْعِدِ. "
            "زَارَ مُوسَى وَعِيسَى الْمُسْتَشْفَى لِلْعِلَاجِ. "
            "نَظَرَتْ زَيْنَبُ فِي الْمَرَايَا قَبْلَ السَّفَرِ إِلَى كَنَدَا."
        ),
        "tts_text": (
            "أَعْطَى الْمُعَلِّمُ هَدَايَا لِلْمُتَفَوِّقِينَ. "
            "تَوَلَّى الْقَائِدُ الْمَسْئُولِيَّةَ حَتَّى تَحَقَّقَ النَّجَاحُ. "
            "اِسْتَدْعَى الْبَاحِثُ الْمُشَارِكِينَ إِلَى الْجَلْسَةِ. "
            "اِسْتَحْيَا الطَّالِبُ مِنَ التَّأَخُّرِ عَنِ الْمَوْعِدِ. "
            "زَارَ مُوسَى وَعِيسَى الْمُسْتَشْفَى لِلْعِلَاجِ. "
            "نَظَرَتْ زَيْنَبُ فِي الْمَرَايَا قَبْلَ السَّفَرِ إِلَى كَنَدَا."
        ),
        "petunjuk": "Dengarkan setiap kalimat lalu tulis dengan memperhatikan bentuk ألف قائمة dan ألف مقصورة.",
    },
    "المستوى ٣ — المتقدم (فقرة أكاديمية)": {
        "audio_local": "audio/istimai_bab2_lvl3.mp3",
        "audio_secret_key": "AUDIO_URL_BAB2_LVL3",
        "jeda_detik": 20,
        "target": (
            "تُعَدُّ الْأَلِفُ اللَّيِّنَةُ فِي أَوَاخِرِ الْكَلِمَاتِ مِنْ مَبَاحِثِ الْإِمْلَاءِ الَّتِي تَسْتَدْعِي دِقَّةً فِي التَّمْيِيزِ بَيْنَ الْأَصْلِ الصَّرْفِيِّ وَالرَّسْمِ الْخَطِّيِّ، "
            "إِذْ يَسْعَى الْبَاحِثُ إِلَى تَحْقِيقِ الِاتِّسَاقِ الْكِتَابِيِّ فِي نُصُوصِهِ الْعِلْمِيَّةِ. "
            "وَقَدْ يَظْهَرُ التَّبَايُنُ بَيْنَ الْأَعْلَامِ وَالْأَفْعَالِ فِي سِيَاقَاتٍ مِثْلَ يَحْيَى وَيَحْيَا، "
            "كَمَا يَتَجَلَّى أَثَرُ السَّبْقِ بِالْيَاءِ فِي أَلْفَاظٍ مِثْلَ هَدَايَا وَمَرَايَا وَالدُّنْيَا، "
            "فَضْلًا عَنِ الْحُرُوفِ وَالْأَسْمَاءِ الْأَعْجَمِيَّةِ كَمُوسَى وَعِيسَى حَتَّى تَبْقَى الذِّكْرَى الْعِلْمِيَّةُ وَاضِحَةً بِلَا لَبْسٍ."
        ),
        "tts_text": (
            "تُعَدُّ الْأَلِفُ اللَّيِّنَةُ فِي أَوَاخِرِ الْكَلِمَاتِ مِنْ مَبَاحِثِ الْإِمْلَاءِ الَّتِي تَسْتَدْعِي دِقَّةً فِي التَّمْيِيزِ بَيْنَ الْأَصْلِ الصَّرْفِيِّ وَالرَّسْمِ الْخَطِّيِّ، "
            "إِذْ يَسْعَى الْبَاحِثُ إِلَى تَحْقِيقِ الِاتِّسَاقِ الْكِتَابِيِّ فِي نُصُوصِهِ الْعِلْمِيَّةِ. "
            "وَقَدْ يَظْهَرُ التَّبَايُنُ بَيْنَ الْأَعْلَامِ وَالْأَفْعَالِ فِي سِيَاقَاتٍ مِثْلَ يَحْيَى وَيَحْيَا، "
            "كَمَا يَتَجَلَّى أَثَرُ السَّبْقِ بِالْيَاءِ فِي أَلْفَاظٍ مِثْلَ هَدَايَا وَمَرَايَا وَالدُّنْيَا، "
            "فَضْلًا عَنِ الْحُرُوفِ وَالْأَسْمَاءِ الْأَعْجَمِيَّةِ كَمُوسَى وَعِيسَى حَتَّى تَبْقَى الذِّكْرَى الْعِلْمِيَّةُ وَاضِحَةً بِلَا لَبْسٍ."
        ),
        "petunjuk": "Dengarkan paragraf akademik dengan saksama, lalu tulis ulang dari hasil simakmu.",
    },
}

# ==========================================
# FUNGSI BANTUAN
# ==========================================
def get_secret(key: str, default: str = "") -> str:
    try:
        return st.secrets[key]
    except Exception:
        return os.environ.get(key, default)


def render_audio_player(soal: dict) -> None:
    local_path = soal["audio_local"]
    secret_url = get_secret(soal["audio_secret_key"], "")

    if secret_url:
        st.audio(secret_url)
        return
    if os.path.exists(local_path):
        st.audio(local_path)
        return

    st.warning("File MP3 belum terpasang. Kamu bisa memutar pembacaan darurat (Browser TTS) di bawah ini:")
    safe_text = json.dumps(soal["tts_text"], ensure_ascii=False)
    components.html(
        f"""
        <div style="display:flex;gap:8px;align-items:center;font-family:sans-serif;">
          <button onclick="putar()" style="padding:8px 14px;border-radius:8px;border:none;background:#2d7a64;color:#fff;cursor:pointer;">
            ▶️ Putar TTS (0.85x)
          </button>
          <button onclick="stopTTS()" style="padding:8px 14px;border-radius:8px;border:1px solid #ccc;background:#fff;cursor:pointer;">
            ⏹ Stop
          </button>
        </div>
        <script>
          function putar() {{
            window.speechSynthesis.cancel();
            const u = new SpeechSynthesisUtterance({safe_text});
            u.lang = "ar-SA";
            u.rate = 0.85;
            window.speechSynthesis.speak(u);
          }}
          function stopTTS() {{
            window.speechSynthesis.cancel();
          }}
        </script>
        """,
        height=52,
    )


def evaluasi_dengan_gemini(target: str, jawaban: str, mustawa: str) -> dict:
    api_key = get_secret("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY belum diatur di Secrets Streamlit.")

    client = genai.Client(api_key=api_key)
    prompt = f"""
Kamu adalah dosen bahasa Arab ahli Imla' (الإملاء العربي).
Tugasmu menilai jawaban *Imla' Istima'i* mahasiswa pada BAB 2: الألف اللينة في أواخر الكلمات ({mustawa}).

TEKS TARGET AUDIO:
{target}

JAWABAN MAHASISWA:
{jawaban}

Aturan penilaian:
1. Fokus utama pada ketepatan **الألف اللينة** (ا vs ى), ejaan huruf, dan tanda baca inti. Toleransi perbedaan harakat opsional.
2. Hitung skor 0–100 secara proporsional.
3. Kembalikan respons **HANYA** dalam format JSON valid berikut (tanpa blok markdown):
{{
  "skor": 85,
  "ringkasan": "Penilaian singkat dalam bahasa Indonesia (1-2 kalimat).",
  "kesalahan": [
    {{
      "ditulis": "kata salah dari mahasiswa",
      "seharusnya": "kata benar",
      "penjelasan": "alasan singkat kaidah Alif Layyinah"
    }}
  ],
  "catatan_arab": "تشجيع قصير باللغة العربية"
}}
"""
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.2,
        ),
    )
    return json.loads(response.text)


def kirim_ke_gsheet(payload: dict) -> tuple[bool, str]:
    webhook_url = get_secret("GSHEET_WEBHOOK_URL")
    token = get_secret("GSHEET_TOKEN")
    if not webhook_url:
        return False, "GSHEET_WEBHOOK_URL belum diatur di Secrets."

    data = {**payload, "token": token}
    try:
        r = requests.post(webhook_url, json=data, timeout=15)
        if r.status_code == 200:
            return True, "Log latihan berhasil direkam ke Google Sheets."
        return False, f"Gagal menyimpan (HTTP {r.status_code})."
    except Exception as e:
        return False, f"Terjadi kesalahan koneksi: {e}"


def ambil_data_gsheet() -> tuple[bool, pd.DataFrame | str]:
    webhook_url = get_secret("GSHEET_WEBHOOK_URL")
    token = get_secret("GSHEET_TOKEN")
    if not webhook_url:
        return False, "GSHEET_WEBHOOK_URL belum diatur di Secrets."

    try:
        r = requests.get(webhook_url, params={"token": token}, timeout=15)
        if r.status_code != 200:
            return False, f"Gagal mengambil data (HTTP {r.status_code})."
        res = r.json()
        if not res.get("ok"):
            return False, res.get("error", "Respons tidak valid dari Apps Script.")
        rows = res.get("rows", [])
        if not rows:
            return True, pd.DataFrame()
        return True, pd.DataFrame(rows)
    except Exception as e:
        return False, f"Terjadi kesalahan koneksi: {e}"


# ==========================================
# ANTARMUKA UTAMA
# ==========================================
st.title("خَرِيطَةُ الْإِمْلَاءِ")
st.subheader("الباب الثاني: الألف اللينة — الإملاء الاستماعي")

tab_latihan, tab_admin = st.tabs(["🎧 Latihan Mahasiswa", "🔐 Panel Admin"])

with tab_latihan:
    st.markdown(
        """
        <div class="note-box">
          <strong>Petunjuk:</strong> Pastikan <strong>autocorrect / koreksi otomatis</strong> dimatikan, gunakan earphone/speaker yang jelas, lalu tulis hasil simakmu.
        </div>
        """,
        unsafe_allow_html=True,
    )

    mustawa = st.selectbox("Pilih المستوى (Tingkatan):", list(SOAL_ISTIMAI.keys()))
    data_soal = SOAL_ISTIMAI[mustawa]
    st.caption(f"⏱️ Saran jeda tulis: ~{data_soal['jeda_detik']} detik · {data_soal['petunjuk']}")

    render_audio_player(data_soal)

    with st.form("form_istimai"):
        jawaban = st.text_area(
            "Hasil Simakanmu / اكتب ما سمعت هنا:",
            height=180,
            placeholder="اكتب النص هنا...",
        )
        submit = st.form_submit_button("✅ Kirim & Nilai", type="primary", use_container_width=True)

    if submit:
        if not jawaban.strip():
            st.warning("Jawaban tidak boleh kosong.")
        else:
            with st.spinner("Sedang menilai ketepatan Alif Layyinah..."):
                try:
                    hasil = evaluasi_dengan_gemini(data_soal["target"], jawaban.strip(), mustawa)
                    skor = hasil.get("skor", 0)

                    st.success(f"**Skor Kamu: {skor} / 100**")
                    st.write(hasil.get("ringkasan", ""))

                    kesalahan = hasil.get("kesalahan", [])
                    if kesalahan:
                        st.markdown("#### 🔍 Rincian Koreksi (الأخطاء الشائعة)")
                        for item in kesalahan:
                            st.markdown(
                                f"- Ditulis: `{item.get('ditulis', '-')}` → Seharusnya: **`{item.get('seharusnya', '-')}`**  \n"
                                f"  _{item.get('penjelasan', '')}_"
                            )
                    else:
                        st.balloons()
                        st.write("ما شاء الله! Semua penulisan Alif Layyinah sudah tepat.")

                    if hasil.get("catatan_arab"):
                        st.markdown(
                            f'<div class="rtl-box" style="font-size:1.2rem; text-align:center;">{hasil["catatan_arab"]}</div>',
                            unsafe_allow_html=True,
                        )

                    with st.expander("📖 Tampilkan Teks Target (Kunci Koreksi)"):
                        st.markdown(f'<div class="rtl-box">{data_soal["target"]}</div>', unsafe_allow_html=True)

                    ok, msg = kirim_ke_gsheet(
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
                    st.error(f"Gagal menilai jawaban: {e}")

with tab_admin:
    st.markdown("### Dashboard Rekap Jawaban & Statistik")
    admin_pass = get_secret("ADMIN_PASSWORD", get_secret("GSHEET_TOKEN", "kharitah-imla-istimai-2"))
    input_pass = st.text_input("Masukkan Password Admin:", type="password", placeholder="Password admin...")

    if input_pass == admin_pass:
        if st.button("🔄 Muat / Segarkan Data"):
            st.session_state.pop("admin_df_istimai", None)

        if "admin_df_istimai" not in st.session_state:
            with st.spinner("Mengambil data dari Google Sheets..."):
                ok, result = ambil_data_gsheet()
                if ok:
                    st.session_state.admin_df_istimai = result
                else:
                    st.error(result)

        df = st.session_state.get("admin_df_istimai")
        if df is not None:
            if df.empty:
                st.info("Belum ada jawaban yang masuk di sheet `kharitah-imla-istimai-2`.")
            else:
                df_view = df.copy()
                df_view["Skor"] = pd.to_numeric(df_view["Skor"], errors="coerce").fillna(0)

                filter_mustawa = st.selectbox(
                    "Filter Mustawa:",
                    ["Semua Mustawa"] + sorted(df_view["Mustawa"].dropna().unique().tolist()),
                )
                if filter_mustawa != "Semua Mustawa":
                    df_view = df_view[df_view["Mustawa"] == filter_mustawa]

                rata_benar = df_view["Skor"].mean()
                rata_salah = max(0.0, 100.0 - rata_benar)
                total_masuk = len(df_view)

                c1, c2, c3 = st.columns(3)
                c1.metric("Total Jawaban Masuk", f"{total_masuk}")
                c2.metric("Rata-rata Benar (%)", f"{rata_benar:.1f}%")
                c3.metric("Rata-rata Salah (%)", f"{rata_salah:.1f}%")

                st.dataframe(df_view, use_container_width=True)

                csv_bytes = df_view.to_csv(index=False).encode("utf-8-sig")
                st.download_button(
                    label="📥 Download Hasil (CSV)",
                    data=csv_bytes,
                    file_name="rekap_kharitah_imla_istimai_bab2.csv",
                    mime="text/csv",
                    use_container_width=True,
                )
    elif input_pass:
        st.error("Password admin salah.")
