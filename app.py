import streamlit as st
import mysql.connector
import pandas as pd
from datetime import datetime
import os
from PIL import Image

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Alumni Event & Merchandise Admin",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# CUSTOM CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
    /* Import Google Font */
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%);
        border-right: 1px solid #334155;
    }
    section[data-testid="stSidebar"] * {
        color: #e2e8f0 !important;
    }
    section[data-testid="stSidebar"] .stRadio label {
        padding: 8px 12px;
        border-radius: 8px;
        cursor: pointer;
        transition: background 0.2s;
        display: block;
    }
    section[data-testid="stSidebar"] .stRadio label:hover {
        background: rgba(255,255,255,0.07);
    }

    /* Main background */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        background: #f8fafc;
    }

    /* Cards */
    .stat-card {
        background: white;
        border-radius: 14px;
        padding: 20px 24px;
        border: 1px solid #e2e8f0;
        box-shadow: 0 1px 3px rgba(0,0,0,0.06);
    }
    .stat-card .number {
        font-size: 2rem;
        font-weight: 700;
        color: #0f172a;
        line-height: 1;
    }
    .stat-card .label {
        font-size: 0.82rem;
        color: #64748b;
        margin-top: 6px;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    /* Page title */
    .page-title {
        font-size: 1.6rem;
        font-weight: 700;
        color: #0f172a;
        margin-bottom: 0.2rem;
    }
    .page-subtitle {
        font-size: 0.9rem;
        color: #64748b;
        margin-bottom: 1.5rem;
    }

    /* Status badges */
    .badge {
        display: inline-block;
        padding: 3px 10px;
        border-radius: 99px;
        font-size: 0.75rem;
        font-weight: 600;
    }
    .badge-pending  { background: #fef9c3; color: #854d0e; }
    .badge-approved { background: #dcfce7; color: #166534; }
    .badge-rejected { background: #fee2e2; color: #991b1b; }

    /* Divider */
    hr { border: none; border-top: 1px solid #e2e8f0; margin: 1.5rem 0; }

    /* Table header styling */
    thead tr th {
        background: #f1f5f9 !important;
        font-weight: 600 !important;
        font-size: 0.82rem !important;
        color: #475569 !important;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    /* Disable button style for dummy menus */
    .dummy-btn {
        background: #f1f5f9;
        color: #94a3b8;
        border: 1px dashed #cbd5e1;
        border-radius: 8px;
        padding: 10px 16px;
        font-size: 0.85rem;
        text-align: center;
        margin-top: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# DATABASE CONNECTION
# ─────────────────────────────────────────────
@st.cache_resource
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        port=3306,
        database="uts",
        user="root",
        password="root"
    )

def get_cursor():
    conn = get_connection()
    if not conn.is_connected():
        conn.reconnect()
    return conn, conn.cursor(dictionary=True)


# ─────────────────────────────────────────────
# DATABASE QUERIES
# ─────────────────────────────────────────────
def fetch_pending_merchandise():
    conn, cur = get_cursor()
    cur.execute("""
        SELECT 
            m.merch_id,
            m.item_name,
            m.category,
            m.price,
            m.stock,
            m.status_approval,
            m.platform_fee_percent,
            m.is_cs_ugm_themed,
            m.is_bundling,
            m.open_date,
            m.close_date,
            u.full_name AS seller_name,
            u.email AS seller_email
        FROM merchandise m
        LEFT JOIN alumni_users u ON m.seller_id = u.user_id
        WHERE m.status_approval = 'Pending'
        ORDER BY m.merch_id DESC
    """)
    rows = cur.fetchall()
    cur.close()
    return rows

def fetch_all_merchandise():
    conn, cur = get_cursor()
    cur.execute("""
        SELECT 
            m.merch_id,
            m.item_name,
            m.category,
            m.price,
            m.stock,
            m.status_approval,
            m.platform_fee_percent,
            m.is_cs_ugm_themed,
            m.is_bundling,
            m.open_date,
            m.close_date,
            u.full_name AS seller_name,
            u.email AS seller_email
        FROM merchandise m
        LEFT JOIN alumni_users u ON m.seller_id = u.user_id
        ORDER BY m.status_approval, m.merch_id DESC
    """)
    rows = cur.fetchall()
    cur.close()
    return rows

def fetch_stats():
    conn, cur = get_cursor()
    cur.execute("""
        SELECT 
            COUNT(*) AS total,
            SUM(status_approval = 'Pending')  AS pending,
            SUM(status_approval = 'Approved') AS approved,
            SUM(status_approval = 'Rejected') AS rejected
        FROM merchandise
    """)
    row = cur.fetchone()
    cur.close()
    return row

def fetch_order_queue():
    conn, cur = get_cursor()
    cur.execute("""
        SELECT
            mo.order_id,
            u.full_name        AS nama_pembeli,
            GROUP_CONCAT(
                m.item_name, ' - ', oi.quantity
                ORDER BY oi.detail_id
                SEPARATOR ', '
            )                  AS barang_yang_dibeli,
            mo.order_status    AS status_akhir,
            (
                SELECT mol.photo_url
                FROM merch_order_logs mol
                WHERE mol.order_id = mo.order_id
                ORDER BY mol.log_timestamp DESC
                LIMIT 1
            )                  AS bukti_foto
        FROM merch_orders mo
        JOIN alumni_users u       ON mo.user_id   = u.user_id
        JOIN merch_order_items oi ON oi.order_id  = mo.order_id
        JOIN merchandise m        ON oi.merch_id  = m.merch_id
        GROUP BY mo.order_id, u.full_name, mo.order_status
        ORDER BY u.full_name ASC, mo.order_id DESC
    """)
    rows = cur.fetchall()
    cur.close()
    return rows

def approve_product(merch_id: int):
    conn, cur = get_cursor()
    cur.execute(
        "UPDATE merchandise SET status_approval = 'Approved' WHERE merch_id = %s",
        (merch_id,)
    )
    conn.commit()
    cur.close()

def reject_product(merch_id: int):
    conn, cur = get_cursor()
    cur.execute(
        "UPDATE merchandise SET status_approval = 'Rejected' WHERE merch_id = %s",
        (merch_id,)
    )
    conn.commit()
    cur.close()


# ─────────────────────────────────────────────
# SIDEBAR NAVIGATION
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🎓 Alumni Admin")
    st.markdown("---")

    menu = st.radio(
        "Navigasi",
        [
            "🏠  Dashboard",
            "✅  Persetujuan Produk",
            "📦  Semua Merchandise",
            "👥  Manajemen Vendor",
            "📋  Daftar Antrean",
            "📊  Laporan & Statistik",
            "⚙️  Pengaturan",
        ],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown(
        "<div style='font-size:0.75rem; color:#64748b; padding:0 4px;'>"
        "Sistem Admin v1.0<br>© 2026 Alumni UGM"
        "</div>",
        unsafe_allow_html=True
    )


# ─────────────────────────────────────────────
# HELPER: render badge HTML
# ─────────────────────────────────────────────
def badge(status: str) -> str:
    cls = {
        "Pending":  "badge-pending",
        "Approved": "badge-approved",
        "Rejected": "badge-rejected",
    }.get(status, "badge-pending")
    return f'<span class="badge {cls}">{status}</span>'


# ─────────────────────────────────────────────
# HELPER: status color for order_status
# ─────────────────────────────────────────────
ORDER_STATUS_STYLE = {
    "Completed":  ("background-color:#dcfce7", "color:#166534", "font-weight:600"),
    "Paid":       ("background-color:#fef9c3", "color:#854d0e", "font-weight:600"),
    "Processing": ("background-color:#fef3c7", "color:#92400e", "font-weight:600"),
    "Unpaid":     ("background-color:#fee2e2", "color:#991b1b", "font-weight:600"),
}

VOUCHING_DIR = os.path.join(os.path.dirname(__file__), "vouching")


# ─────────────────────────────────────────────
# PAGE: DASHBOARD
# ─────────────────────────────────────────────
def page_dashboard():
    st.markdown('<div class="page-title">🏠 Dashboard</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Ringkasan sistem merchandise alumni</div>', unsafe_allow_html=True)

    stats = fetch_stats()

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""
            <div class="stat-card">
                <div class="number">{stats['total'] or 0}</div>
                <div class="label">Total Produk</div>
            </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
            <div class="stat-card" style="border-left: 4px solid #eab308;">
                <div class="number" style="color:#854d0e">{stats['pending'] or 0}</div>
                <div class="label">Menunggu Persetujuan</div>
            </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
            <div class="stat-card" style="border-left: 4px solid #22c55e;">
                <div class="number" style="color:#166534">{stats['approved'] or 0}</div>
                <div class="label">Disetujui</div>
            </div>""", unsafe_allow_html=True)
    with c4:
        st.markdown(f"""
            <div class="stat-card" style="border-left: 4px solid #ef4444;">
                <div class="number" style="color:#991b1b">{stats['rejected'] or 0}</div>
                <div class="label">Ditolak</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    if (stats['pending'] or 0) > 0:
        st.info(f"⚠️ Ada **{stats['pending']} produk** yang menunggu persetujuan. Buka menu **Persetujuan Produk** untuk meninjau.")
    else:
        st.success("✅ Semua produk telah ditinjau. Tidak ada antrian pending.")

    # ── Daftar Antrean Pesanan ──────────────────
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("### 📋 Daftar Antrean")
    st.markdown('<div class="page-subtitle">Semua pesanan merchandise beserta status terkini dan bukti foto pengambilan</div>', unsafe_allow_html=True)

    orders = fetch_order_queue()

    if not orders:
        st.warning("Belum ada data pesanan.")
        return

    # ── Header row ──────────────────────────────
    STATUS_BG = {
        "Completed":  "#dcfce7",
        "Paid":       "#fef9c3",
        "Processing": "#fef3c7",
        "Unpaid":     "#fee2e2",
    }
    STATUS_FG = {
        "Completed":  "#166534",
        "Paid":       "#854d0e",
        "Processing": "#92400e",
        "Unpaid":     "#991b1b",
    }

    # Column widths: checkbox | id | name | items | status | photo
    col_w = [0.4, 0.7, 1.3, 4.5, 1.2, 0.9]

    # Header
    h0, h1, h2, h3, h4, h5 = st.columns(col_w)
    with h0: st.markdown("&nbsp;", unsafe_allow_html=True)
    with h1: st.markdown("**ID_Pesanan**")
    with h2: st.markdown("**↑ Nama_Pembeli**")
    with h3: st.markdown("**Barang_Yang_Dibeli**")
    with h4: st.markdown("**Status_Akhir**")
    with h5: st.markdown("**Bukti Foto**")

    st.markdown("<hr style='margin:4px 0 8px 0'>", unsafe_allow_html=True)

    for row in orders:
        status    = row['status_akhir'] or 'Unpaid'
        photo_url = row['bukti_foto']
        bg        = STATUS_BG.get(status, "#f1f5f9")
        fg        = STATUS_FG.get(status, "#374151")

        c0, c1, c2, c3, c4, c5 = st.columns(col_w)

        with c0:
            st.checkbox("", key=f"chk_{row['order_id']}", label_visibility="collapsed")

        with c1:
            st.markdown(f"<div style='padding:6px 0; font-size:0.85rem;'>{row['order_id']}</div>",
                        unsafe_allow_html=True)

        with c2:
            st.markdown(f"<div style='padding:6px 0; font-size:0.85rem;'>{row['nama_pembeli']}</div>",
                        unsafe_allow_html=True)

        with c3:
            barang = row['barang_yang_dibeli'] or '-'
            st.markdown(
                f"<div style='padding:6px 0; font-size:0.82rem; color:#374151;'>{barang}</div>",
                unsafe_allow_html=True
            )

        with c4:
            st.markdown(
                f"<div style='padding:4px 10px; background:{bg}; color:{fg}; "
                f"font-weight:600; font-size:0.82rem; border-radius:6px; "
                f"display:inline-block; margin-top:4px;'>{status}</div>",
                unsafe_allow_html=True
            )

        with c5:
            if photo_url:
                # Build path: vouching/<filename>
                filename  = os.path.basename(photo_url)
                img_path  = os.path.join(VOUCHING_DIR, filename)
                if os.path.exists(img_path):
                    try:
                        img = Image.open(img_path)
                        img.thumbnail((48, 48))
                        st.image(img)
                    except Exception:
                        st.markdown("<small>⚠️</small>", unsafe_allow_html=True)
                else:
                    st.markdown(
                        f"<div style='font-size:0.75rem; color:#94a3b8; padding-top:8px;' "
                        f"title='{photo_url}'>📷</div>",
                        unsafe_allow_html=True
                    )
            else:
                st.markdown(
                    "<div style='font-size:0.75rem; color:#94a3b8; padding-top:8px;'>None</div>",
                    unsafe_allow_html=True
                )


# ─────────────────────────────────────────────
# PAGE: PERSETUJUAN PRODUK (FUNCTIONAL)
# ─────────────────────────────────────────────
def page_approval():
    st.markdown('<div class="page-title">✅ Persetujuan Produk</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Tinjau dan setujui merchandise baru dari penjual sebelum ditampilkan ke katalog publik</div>', unsafe_allow_html=True)

    # Refresh state key
    if "approval_refresh" not in st.session_state:
        st.session_state.approval_refresh = 0

    pending = fetch_pending_merchandise()

    if not pending:
        st.success("✅ Tidak ada produk dengan status **Pending** saat ini.")
        return

    st.markdown(f"**{len(pending)} produk** menunggu persetujuan", unsafe_allow_html=False)
    st.markdown("<hr>", unsafe_allow_html=True)

    for item in pending:
        with st.container():
            col_info, col_action = st.columns([5, 2])

            with col_info:
                st.markdown(f"### {item['item_name']}")

                sub1, sub2, sub3 = st.columns(3)
                with sub1:
                    st.markdown(f"**ID Produk:** `{item['merch_id']}`")
                    st.markdown(f"**Kategori:** {item['category']}")
                    st.markdown(f"**Harga:** Rp {item['price']:,.0f}")
                with sub2:
                    st.markdown(f"**Stok:** {item['stock']}")
                    st.markdown(f"**Platform Fee:** {item['platform_fee_percent']}%")
                    themed = "✅ Ya" if item['is_cs_ugm_themed'] else "❌ Tidak"
                    st.markdown(f"**CS UGM Themed:** {themed}")
                with sub3:
                    st.markdown(f"**Penjual:** {item['seller_name'] or '-'}")
                    st.markdown(f"**Email:** {item['seller_email'] or '-'}")
                    bundling = "✅ Ya" if item['is_bundling'] else "❌ Tidak"
                    st.markdown(f"**Bundling:** {bundling}")

            with col_action:
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown(f"**Status saat ini:** {badge(item['status_approval'])}", unsafe_allow_html=True)
                st.markdown("<br>", unsafe_allow_html=True)

                btn_col1, btn_col2 = st.columns(2)
                with btn_col1:
                    if st.button("✅ Setujui", key=f"approve_{item['merch_id']}", use_container_width=True, type="primary"):
                        approve_product(item['merch_id'])
                        st.success(f"Produk **{item['item_name']}** telah **disetujui**!")
                        st.rerun()
                with btn_col2:
                    if st.button("❌ Tolak", key=f"reject_{item['merch_id']}", use_container_width=True):
                        reject_product(item['merch_id'])
                        st.error(f"Produk **{item['item_name']}** telah **ditolak**.")
                        st.rerun()

        st.markdown("<hr>", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# PAGE: SEMUA MERCHANDISE (DISPLAY ONLY)
# ─────────────────────────────────────────────
def page_all_merchandise():
    st.markdown('<div class="page-title">📦 Semua Merchandise</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Daftar seluruh produk merchandise yang terdaftar dalam sistem</div>', unsafe_allow_html=True)

    # Filter
    col_f1, col_f2, col_f3 = st.columns([2, 2, 3])
    with col_f1:
        filter_status = st.selectbox("Filter Status", ["Semua", "Pending", "Approved", "Rejected"])
    with col_f2:
        filter_cat = st.selectbox("Filter Kategori", ["Semua", "Apparel", "Accessories", "Bundling Package"])
    with col_f3:
        search = st.text_input("🔍 Cari nama produk...", placeholder="Ketik nama produk")

    all_merch = fetch_all_merchandise()

    # Apply filters
    filtered = all_merch
    if filter_status != "Semua":
        filtered = [r for r in filtered if r['status_approval'] == filter_status]
    if filter_cat != "Semua":
        filtered = [r for r in filtered if r['category'] == filter_cat]
    if search:
        filtered = [r for r in filtered if search.lower() in (r['item_name'] or '').lower()]

    st.markdown(f"Menampilkan **{len(filtered)}** dari **{len(all_merch)}** produk")
    st.markdown("<hr>", unsafe_allow_html=True)

    if not filtered:
        st.warning("Tidak ada produk yang sesuai filter.")
        return

    # Build display dataframe
    display_rows = []
    for r in filtered:
        display_rows.append({
            "ID": r['merch_id'],
            "Nama Produk": r['item_name'],
            "Kategori": r['category'],
            "Harga (Rp)": f"{r['price']:,.0f}",
            "Stok": r['stock'],
            "Penjual": r['seller_name'] or '-',
            "Status": r['status_approval'],
            "Fee %": r['platform_fee_percent'],
        })

    df = pd.DataFrame(display_rows)

    # Color-code status column
    def highlight_status(val):
        colors = {
            "Pending":  "background-color:#fef9c3; color:#854d0e; font-weight:600",
            "Approved": "background-color:#dcfce7; color:#166534; font-weight:600",
            "Rejected": "background-color:#fee2e2; color:#991b1b; font-weight:600",
        }
        return colors.get(val, "")

    styled = df.style.applymap(highlight_status, subset=["Status"])
    st.dataframe(styled, use_container_width=True, height=500)


# ─────────────────────────────────────────────
# PAGE: DUMMY (placeholder pages)
# ─────────────────────────────────────────────
def page_dummy(title: str, icon: str, desc: str):
    st.markdown(f'<div class="page-title">{icon} {title}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="page-subtitle">{desc}</div>', unsafe_allow_html=True)
    st.markdown("<hr>", unsafe_allow_html=True)
    st.info("🚧 Halaman ini belum diimplementasikan. Fitur akan tersedia pada versi berikutnya.")

    # Show dummy button examples
    col1, col2, col3 = st.columns(3)
    with col1:
        st.button("➕ Tambah Data", disabled=True, use_container_width=True)
    with col2:
        st.button("✏️ Edit", disabled=True, use_container_width=True)
    with col3:
        st.button("🗑️ Hapus", disabled=True, use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(
        '<div class="dummy-btn">📋 Tabel data akan ditampilkan di sini</div>',
        unsafe_allow_html=True
    )


# ─────────────────────────────────────────────
# ROUTER
# ─────────────────────────────────────────────
if menu == "🏠  Dashboard":
    page_dashboard()

elif menu == "✅  Persetujuan Produk":
    page_approval()

elif menu == "📦  Semua Merchandise":
    page_all_merchandise()

elif menu == "👥  Manajemen Vendor":
    page_dummy("Manajemen Vendor", "👥", "Kelola data vendor dan penjual yang terdaftar di sistem.")

elif menu == "📋  Daftar Antrean":
    page_dummy("Daftar Antrean", "📋", "Pantau antrean pesanan merchandise yang sedang diproses.")

elif menu == "📊  Laporan & Statistik":
    page_dummy("Laporan & Statistik", "📊", "Visualisasi data penjualan dan performa merchandise.")

elif menu == "⚙️  Pengaturan":
    page_dummy("Pengaturan", "⚙️", "Konfigurasi sistem dan preferensi administrator.")