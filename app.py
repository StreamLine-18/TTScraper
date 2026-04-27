import streamlit as st
import pandas as pd
from urllib.parse import urlparse
from scraper import scrape_tiktok_comments, CaptchaDetectedError

st.set_page_config(
    page_title="TikTok Comment Scraper",
    page_icon="🎵",
    layout="wide",
)

# ─── Global styles ────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* ── Dark page background ── */
    .stApp {
        background: #0d0f14;
    }

    /* ── Hero banner ── */
    .hero {
        background: linear-gradient(135deg, #1a0533 0%, #0d1a3a 50%, #051a2e 100%);
        border: 1px solid rgba(255,255,255,0.07);
        border-radius: 20px;
        padding: 36px 40px;
        margin-bottom: 24px;
        position: relative;
        overflow: hidden;
    }
    .hero::before {
        content: '';
        position: absolute;
        top: -60px; right: -60px;
        width: 260px; height: 260px;
        background: radial-gradient(circle, rgba(105,57,226,0.35) 0%, transparent 70%);
        border-radius: 50%;
    }
    .hero::after {
        content: '';
        position: absolute;
        bottom: -40px; left: 40%;
        width: 200px; height: 200px;
        background: radial-gradient(circle, rgba(0,205,255,0.15) 0%, transparent 70%);
        border-radius: 50%;
    }
    .hero-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: rgba(105,57,226,0.25);
        border: 1px solid rgba(105,57,226,0.5);
        border-radius: 20px;
        padding: 4px 12px;
        font-size: 12px;
        font-weight: 600;
        color: #c4a8ff;
        letter-spacing: 0.5px;
        margin-bottom: 14px;
    }
    .hero-title {
        font-size: 36px;
        font-weight: 800;
        margin: 0 0 8px 0;
        background: linear-gradient(90deg, #ffffff 0%, #c4a8ff 60%, #69c1ff 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        line-height: 1.2;
    }
    .hero-sub {
        font-size: 15px;
        color: #8892a4;
        margin: 0 0 20px 0;
    }
    .step-grid {
        display: flex;
        gap: 12px;
        flex-wrap: wrap;
    }
    .step-item {
        display: flex;
        align-items: flex-start;
        gap: 10px;
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.07);
        border-radius: 10px;
        padding: 10px 14px;
        flex: 1;
        min-width: 160px;
    }
    .step-num {
        background: linear-gradient(135deg, #6939e2, #3b82f6);
        color: #fff;
        width: 22px; height: 22px;
        border-radius: 50%;
        font-size: 11px;
        font-weight: 700;
        display: flex; align-items: center; justify-content: center;
        flex-shrink: 0;
        margin-top: 1px;
    }
    .step-text {
        font-size: 13px;
        color: #b0bac8;
        line-height: 1.4;
    }

    /* ── Input card ── */
    .input-card {
        background: #131720;
        border: 1px solid #1e2535;
        border-radius: 16px;
        padding: 24px 28px;
        margin-bottom: 20px;
    }
    .card-label {
        font-size: 11px;
        font-weight: 600;
        color: #6939e2;
        letter-spacing: 1px;
        text-transform: uppercase;
        margin-bottom: 16px;
    }

    /* ── Override Streamlit widget labels ── */
    .stTextInput label, .stNumberInput label {
        color: #8892a4 !important;
        font-size: 13px !important;
        font-weight: 500 !important;
    }
    .stTextInput input, .stNumberInput input {
        background: #0d0f14 !important;
        border: 1px solid #1e2535 !important;
        border-radius: 10px !important;
        color: #e8ecf2 !important;
        font-size: 14px !important;
    }
    .stTextInput input:focus, .stNumberInput input:focus {
        border-color: #6939e2 !important;
        box-shadow: 0 0 0 3px rgba(105,57,226,0.15) !important;
    }

    /* ── Primary button ── */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #6939e2 0%, #3b82f6 100%) !important;
        border: none !important;
        border-radius: 10px !important;
        color: #fff !important;
        font-weight: 700 !important;
        font-size: 15px !important;
        padding: 12px 0 !important;
        letter-spacing: 0.3px;
        transition: opacity 0.2s, transform 0.1s;
    }
    .stButton > button[kind="primary"]:hover {
        opacity: 0.88 !important;
        transform: translateY(-1px);
    }

    /* ── Log container ── */
    .log-card {
        background: #0a0c10;
        border: 1px solid #1e2535;
        border-radius: 14px;
        padding: 18px 20px;
        margin-bottom: 20px;
    }
    .log-title {
        font-size: 11px;
        font-weight: 600;
        color: #6939e2;
        letter-spacing: 1px;
        text-transform: uppercase;
        margin-bottom: 10px;
    }

    /* ── Stat cards ── */
    .stat-card {
        background: linear-gradient(135deg, #131720 0%, #0f1420 100%);
        border: 1px solid #1e2535;
        border-radius: 14px;
        padding: 20px 24px;
        margin-bottom: 16px;
        text-align: center;
    }
    .stat-value {
        font-size: 36px;
        font-weight: 800;
        background: linear-gradient(135deg, #ffffff, #c4a8ff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        line-height: 1.1;
        margin-bottom: 4px;
    }
    .stat-label {
        font-size: 13px;
        color: #6b7588;
        font-weight: 500;
    }

    /* ── Results label ── */
    .results-label {
        font-size: 11px;
        font-weight: 600;
        color: #6939e2;
        letter-spacing: 1px;
        text-transform: uppercase;
        margin: 20px 0 12px 0;
    }

    /* ── Dataframe tweaks ── */
    .stDataFrame {
        border-radius: 12px !important;
        overflow: hidden !important;
    }

    /* ── Download button ── */
    .stDownloadButton > button {
        background: rgba(105,57,226,0.12) !important;
        border: 1px solid rgba(105,57,226,0.4) !important;
        border-radius: 10px !important;
        color: #c4a8ff !important;
        font-weight: 600 !important;
        font-size: 14px !important;
        margin-top: 12px !important;
        transition: background 0.2s;
    }
    .stDownloadButton > button:hover {
        background: rgba(105,57,226,0.25) !important;
    }

    /* ── Success / warning / error ── */
    .stSuccess, .stWarning, .stError {
        border-radius: 10px !important;
    }

    /* ── Hide Streamlit chrome ── */
    #MainMenu, footer, header { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ─── Hero ─────────────────────────────────────────────────────────────────────
st.markdown(
    """
    <div class="hero">
        <div class="hero-badge">🎵 &nbsp;Playwright · Python</div>
        <p class="hero-title">TikTok Comment Scraper</p>
        <p class="hero-sub">Ambil komentar & nama akun dari video TikTok mana pun — export ke CSV dalam hitungan detik.</p>
        <div class="step-grid">
            <div class="step-item">
                <div class="step-num">1</div>
                <div class="step-text">Tempel URL video TikTok</div>
            </div>
            <div class="step-item">
                <div class="step-num">2</div>
                <div class="step-text">Tentukan jumlah komentar</div>
            </div>
            <div class="step-item">
                <div class="step-num">3</div>
                <div class="step-text">Klik <b>Scrape</b>, pantau log</div>
            </div>
            <div class="step-item">
                <div class="step-num">4</div>
                <div class="step-text">Selesaikan CAPTCHA jika muncul</div>
            </div>
            <div class="step-item">
                <div class="step-num">5</div>
                <div class="step-text">Download CSV</div>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ─── Helpers ──────────────────────────────────────────────────────────────────
def is_valid_tiktok_url(value: str) -> bool:
    try:
        parsed = urlparse(value.strip())
    except Exception:
        return False
    if parsed.scheme not in {"http", "https"}:
        return False
    host = (parsed.netloc or "").lower()
    return host == "tiktok.com" or host.endswith(".tiktok.com")


# ─── Input card ───────────────────────────────────────────────────────────────
st.markdown('<div class="input-card"><div class="card-label">⚙ Konfigurasi Scraping</div>', unsafe_allow_html=True)

col_url, col_count = st.columns([4, 1])
with col_url:
    url = st.text_input(
        "URL Video TikTok",
        placeholder="https://www.tiktok.com/@username/video/1234567890",
    )
with col_count:
    max_comments = st.number_input(
        "Jumlah komentar",
        min_value=10,
        max_value=1000,
        value=50,
        step=10,
    )

scrape_btn = st.button("🚀  Scrape Komentar", use_container_width=True, type="primary")
st.markdown("</div>", unsafe_allow_html=True)


# ─── Scraping flow ────────────────────────────────────────────────────────────
if scrape_btn:
    if not url:
        st.error("⚠️  Masukkan URL terlebih dahulu.")
    elif not is_valid_tiktok_url(url):
        st.error("⚠️  URL tidak valid. Masukkan URL video TikTok yang benar.")
    else:
        # Live log panel
        st.markdown('<div class="log-card"><div class="log-title">📡 Log Proses</div>', unsafe_allow_html=True)
        log_placeholder = st.empty()
        st.markdown("</div>", unsafe_allow_html=True)

        logs: list[str] = []

        def push_log(message: str) -> None:
            logs.append(message)
            tail = logs[-25:]
            log_placeholder.code("\n".join(tail), language="text")

        comments: list[dict] = []

        try:
            with st.spinner("Sedang mengambil komentar…"):
                push_log("Mulai scraping…")
                comments = scrape_tiktok_comments(url, max_comments, progress_callback=push_log)
                push_log("Scraping selesai ✓")
        except CaptchaDetectedError as exc:
            st.warning(
                "🔒  CAPTCHA terdeteksi. Selesaikan di browser yang terbuka, lalu klik Scrape lagi.",
                icon="🔒",
            )
            st.caption(f"Detail: {exc}")
        except Exception as exc:
            st.error(
                "❌  Scraper gagal. Pastikan menggunakan Python 3.11/3.12 dan Playwright sudah terinstall.",
                icon="❌",
            )
            st.caption(f"Detail: {exc}")

        # ─── Results ──────────────────────────────────────────────────────────
        if comments:
            df = pd.DataFrame(comments)
            total_comments = len(df)
            unique_accounts = df["account"].nunique() if "account" in df.columns else 0

            st.success(f"✅  Berhasil mengambil **{total_comments}** komentar dari **{unique_accounts}** akun unik.")

            m1, m2 = st.columns(2)
            with m1:
                st.markdown(
                    f'<div class="stat-card">'
                    f'<div class="stat-value">{total_comments:,}</div>'
                    f'<div class="stat-label">Total Komentar</div>'
                    f"</div>",
                    unsafe_allow_html=True,
                )
            with m2:
                st.markdown(
                    f'<div class="stat-card">'
                    f'<div class="stat-value">{unique_accounts:,}</div>'
                    f'<div class="stat-label">Akun Unik</div>'
                    f"</div>",
                    unsafe_allow_html=True,
                )

            st.markdown('<div class="results-label">📋 Hasil Komentar</div>', unsafe_allow_html=True)
            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "account": st.column_config.TextColumn("👤 Akun", width="medium"),
                    "comment": st.column_config.TextColumn("💬 Komentar", width="large"),
                },
            )

            csv = df.to_csv(index=False).encode("utf-8")
            st.download_button(
                "⬇️  Download CSV",
                csv,
                "tiktok_comments.csv",
                "text/csv",
                use_container_width=True,
            )
        elif scrape_btn:
            st.warning("⚠️  Komentar tidak ditemukan atau akses dibatasi TikTok.")