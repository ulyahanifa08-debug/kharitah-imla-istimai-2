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
        "kode": "lvl1",
        "audio_local": "audio/istimai_bab2_lvl1.mp3",
        "audio_secret": "AUDIO_URL_BAB2_LVL1",
        "jeda": 12,
        "target": "خَطَا — سَمَا — رَمَى — مَشَى — عَصًا — فَتًى — عَلَا — سَعَى — إِلَى — عَلَى",
        "tts": "خَطَا. سَمَا. رَمَى. مَشَى. عَصًا. فَتًى. عَلَا. سَعَى. إِلَى. عَلَى.",
        "deskripsi": "10 kosakata dasar (tsulatsi & huruf). Dengarkan audio, lalu tulis tanpa melihat teks.",
    },
    "المستوى ٢ — المتوسط (جمل)": {
        "kode": "lvl2",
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
        "kode": "lvl3",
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

MUQADDIMAH_DEFAULT = {
    "المستوى ١ — المبتدئ (مفردات)": "السَّلَامُ عَلَيْكُمْ. هَذَا تَدْرِيبُ الْإِمْلَاءِ الِاسْتِمَاعِيِّ لِلْأَلِفِ اللَّيِّنَةِ، الْمُسْتَوَى الْأَوَّلُ: مُفْرَدَاتٌ. اِسْتَمِعْ جَيِّدًا ثُمَّ اكْتُبْ.",
    "المستوى ٢ — المتوسط (جمل)": "السَّلَامُ عَلَيْكُمْ. هَذَا تَدْرِيبُ الْإِمْلَاءِ الِاسْتِمَاعِيِّ لِلْأَلِفِ اللَّيِّنَةِ، الْمُسْتَوَى الثَّانِي: جُمَلٌ. اِسْتَمِعْ إِلَى كُلِّ جُمْلَةٍ ثُمَّ اكْتُبْ.",
    "المستوى ٣ — المتقدم (فقرة أكاديمية)": "السَّلَامُ عَلَيْكُمْ. هَذَا تَدْرِيبُ الْإِمْلَاءِ الِاسْتِمَاعِيِّ لِلْأَلِفِ اللَّيِّنَةِ، الْمُسْتَوَى الثَّالِثُ: فِقْرَةٌ أَكَادِيمِيَّةٌ.",
}

EDGE_VOICES = {
    "Hamed (ar-SA - Pria)": "ar-SA-HamedNeural",
    "Zariyah (ar-SA - Wanita)": "ar-SA-ZariyahNeural",
    "Salma (eg-EG - Wanita)": "eg-EG-SalmaNeural",
    "Shakir (eg-EG - Pria)": "eg-EG-ShakirNeural",
}


# ==========================================
# FUNGSI BANTUAN
# ==========================================
def get_secret(key: str, default: str = "") -> str:
    try:
        val = st.secrets[key]
        return "" if val is None else str(val)
    except Exception:
        return os.environ.get(key, default)


def get_items_for_tts(soal: dict, mustawa: str) -> list[str]:
    raw = soal["tts"].strip()
    if "المستوى ١" in mustawa:
        parts = [p.strip() for p in raw.replace("—", ".").split(".") if p.strip()]
        if len(parts) == 1 and " " in parts[0]:
            return [w.strip() for w in parts[0].split() if w.strip()]
        return parts
    return [p.strip() for p in raw.split(".") if p.strip()]


@st.cache_data(show_spinner=False)
def synthesize_mp3_bytes(lines: tuple[str, ...], voice: str, rate_pct: int, repeat: int) -> bytes | None:
    try:
        import asyncio
        import edge_tts
    except Exception:
        return None

    rate_str = f"{rate_pct:+d}%"

    async def _run() -> bytes:
        buf = bytearray()
        for line in lines:
            for _ in range(repeat):
                comm = edge_tts.Communicate(line, voice=voice, rate=rate_str)
                async for chunk in comm.stream():
                    if chunk["type"] == "audio":
                        buf.extend(chunk["data"])
        return bytes(buf)

    try:
        loop = asyncio.new_event_loop()
        try:
            return loop.run_until_complete(_run())
        finally:
            loop.close()
    except Exception:
        return None


def render_audio_section(soal: dict, mustawa: str) -> None:
    audio_url = get_secret(soal["audio_secret"], "").strip()
    local_path = soal["audio_local"]
    kode = soal["kode"]

    st.markdown("#### 🔊 Audio Dikte (الإملاء الاستماعي)")

    if audio_url:
        st.audio(audio_url)
    elif os.path.exists(local_path):
        st.audio(local_path)
    else:
        st.info(
            "Audio MP3 belum tersedia untuk level ini — gunakan pemutar TTS cadangan di bawah "
            "(boleh menulis tanpa harakat)."
        )

    with st.expander("🎛️ Atur & Buat Audio Dikte Sendiri", expanded=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            pakai_muqaddimah = st.checkbox("Sertakan muqaddimah", value=True, key=f"muq_chk_{kode}")
        with c2:
            ulangan = st.slider("Ulangan per butir", min_value=1, max_value=5, value=3, key=f"rep_{kode}")
        with c3:
            kecepatan = st.slider("Kecepatan", min_value=0.65, max_value=1.25, value=0.85, step=0.05, key=f"spd_{kode}")

        c4, c5 = st.columns(2)
        with c4:
            jeda_ulang = st.number_input("Jeda antar ulangan (detik)", min_value=0.5, max_value=10.0, value=1.2, step=0.5, key=f"p_rep_{kode}")
        with c5:
            jeda_butir = st.number_input("Jeda antar butir (detik)", min_value=1.0, max_value=25.0, value=float(soal["jeda"]), step=1.0, key=f"p_itm_{kode}")

        muq_teks = st.text_area(
            "Teks Muqaddimah (Arab)",
            value=MUQADDIMAH_DEFAULT.get(mustawa, "السَّلَامُ عَلَيْكُمْ. اِسْتَمِعْ جَيِّدًا."),
            height=70,
            key=f"muq_txt_{kode}",
        )

        voice_label = st.selectbox("Pilihan Suara (untuk Export MP3)", list(EDGE_VOICES.keys()), key=f"v_edge_{kode}")

        items = get_items_for_tts(soal, mustawa)
        queue = []
        if pakai_muqaddimah and muq_teks.strip():
            queue.append({"text": muq_teks.strip(), "pause_after": 1.2})
        for it in items:
            for r_idx in range(ulangan):
                pause = jeda_ulang if r_idx < ulangan - 1 else jeda_butir
                queue.append({"text": it, "pause_after": pause})

        queue_json = json.dumps(queue, ensure_ascii=False)

        components.html(
            f"""
            <div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center;font-family:sans-serif;">
              <select id="voiceSelect_{kode}" style="padding:7px 10px;border-radius:8px;border:1px solid #b8d5ca;background:#fff;color:#1c3831;max-width:260px;">
                <option value="">Suara Browser (Otomatis Arab)</option>
              </select>
              <button onclick="startQueue_{kode}()" style="padding:8px 16px;border-radius:8px;border:none;background:#2f7d67;color:#fff;font-weight:600;cursor:pointer;">
                ▶️ Putar Audio ({kecepatan:.2f}x)
              </button>
              <button onclick="stopQueue_{kode}()" style="padding:8px 14px;border-radius:8px;border:1px solid #b8d5ca;background:#fff;color:#1c3831;cursor:pointer;">
                ⏹ Stop
              </button>
              <span id="status_{kode}" style="font-size:0.85rem;color:#3d6b5e;">Siap</span>
            </div>
            <script>
              const items_{kode} = {queue_json};
              let stopped_{kode} = false;
              let timer_{kode} = null;

              function populateVoices_{kode}() {{
                const sel = document.getElementById("voiceSelect_{kode}");
                const voices = window.speechSynthesis.getVoices() || [];
                const arVoices = voices.filter(v => v.lang && v.lang.toLowerCase().startsWith("ar"));
                const list = arVoices.length ? arVoices : voices;
                const current = sel.value;
                sel.innerHTML = '<option value="">Suara Browser (Otomatis Arab)</option>';
                list.forEach((v) => {{
                  const opt = document.createElement("option");
                  opt.value = v.name;
                  opt.textContent = `${{v.name}} (${{v.lang}})`;
                  sel.appendChild(opt);
                }});
                if (current) sel.value = current;
              }}
              populateVoices_{kode}();
              if (window.speechSynthesis.onvoiceschanged !== undefined) {{
                window.speechSynthesis.onvoiceschanged = populateVoices_{kode};
              }}

              function stopQueue_{kode}() {{
                stopped_{kode} = true;
                if (timer_{kode}) clearTimeout(timer_{kode});
                window.speechSynthesis.cancel();
                document.getElementById("status_{kode}").textContent = "Dihentikan";
              }}

              function startQueue_{kode}() {{
                stopQueue_{kode}();
                stopped_{kode} = false;
                const selName = document.getElementById("voiceSelect_{kode}").value;
                const voices = window.speechSynthesis.getVoices() || [];
                const chosen = voices.find(v => v.name === selName) || null;

                function speakIdx(i) {{
                  if (stopped_{kode} || i >= items_{kode}.length) {{
                    document.getElementById("status_{kode}").textContent = stopped_{kode} ? "Dihentikan" : "Selesai";
                    return;
                  }}
                  const entry = items_{kode}[i];
                  const utter = new SpeechSynthesisUtterance(entry.text);
                  utter.lang = "ar-SA";
                  utter.rate = {kecepatan};
                  if (chosen) utter.voice = chosen;
                  document.getElementById("status_{kode}").textContent = `Membaca ${{i + 1}}/${{items_{kode}.length}}`;
                  utter.onend = () => {{
                    if (stopped_{kode}) return;
                    timer_{kode} = setTimeout(() => speakIdx(i + 1), entry.pause_after * 1000);
                  }};
                  utter.onerror = () => speakIdx(i + 1);
                  window.speechSynthesis.speak(utter);
                }}
                speakIdx(0);
              }}
            </script>
            """,
            height=54,
        )

        if st.button("💾 Buat & Unduh File MP3 (edge-tts)", key=f"dl_btn_{kode}"):
            lines_mp3 = tuple(([muq_teks.strip()] if (pakai_muqaddimah and muq_teks.strip()) else []) + items)
            rate_pct = int(round((kecepatan - 1.0) * 100))
            with st.spinner("Menyusun MP3..."):
                mp3_bytes = synthesize_mp3_bytes(lines_mp3, EDGE_VOICES[voice_label], rate_pct, ulangan)
            if mp3_bytes:
                st.download_button(
                    label="⬇️ Unduh MP3 Hasil Racikan",
                    data=mp3_bytes,
                    file_name=f"istimai_bab2_{kode}.mp3",
                    mime="audio/mpeg",
                    key=f"dl_save_{kode}",
                )
            else:
                st.warning("MP3 server tidak tersedia di lingkungan ini; gunakan pemutar TTS browser di atas.")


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

    render_audio_section(soal, mustawa)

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
