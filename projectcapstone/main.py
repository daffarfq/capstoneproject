# main.py
import streamlit as st
import plotly.express as px
import pandas as pd  
import os

from logic.loader import load_data_sql
from logic.filter import filter_df
from logic.compute import summary_stats
from logic.sorter import sort_bulan
from logic import crud

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="Dashboard Rekap 2024",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CSS ---
st.markdown("""
<style>
/* Overall app background */
.stApp {
    background-color: #121212;
    color: #e0e0e0;
}

/* Metric cards style */
.metric-card {
    background-color: #1f1f1f;
    padding: 20px 25px;
    border-radius: 18px;
    box-shadow: 0px 4px 15px rgba(0,0,0,0.5);
    color: #ffffff;
    margin-bottom: 20px;
}

/* Section title inside card */
.section-title {
    font-size: 22px !important;
    font-weight: bold;
    margin-top: 0px;
    margin-bottom: 15px;
    color: #ffffff !important;
}

/* Table */
.stDataFrame table {
    color: #e0e0e0;
    background-color: #1f1f1f;
}

/* Optional: scrollbar for long tables */
.stDataFrame div[data-testid="stVerticalBlock"] {
    max-height: 400px;
    overflow-y: auto;
}
</style>
""", unsafe_allow_html=True)

# --- Top menu ---
from streamlit_option_menu import option_menu
selected = option_menu(
    menu_title=None,
    options=["Dashboard","Data Pesanan","Katalog","Pengaturan"],
    icons=["bar-chart","table","file-earmark-pdf","gear"],
    orientation="horizontal"
)

# --- Load Data ---
df = load_data_sql()
df = sort_bulan(df)

if selected == "Dashboard":
    st.title("📊 Dashboard Rekap 2024")
    
    # --- Stats Summary ---
    stats = summary_stats(df)
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Pesanan", stats["total_pesanan"])
    c2.metric("Total Jumlah Produk", f"{stats['total_jumlah']:,}")
    c3.metric("Total Omzet (Rp)", f"{stats['total_omzet']:,.0f}")
    
    st.markdown("---")
    
    # --- Filter Data ---
    bulan_filter = st.multiselect(
        "Filter Bulan",
        options=list(df["bulan"].unique()) if "bulan" in df.columns else [],
        default=list(df["bulan"].unique()) if "bulan" in df.columns else []
    )
    df_filtered = filter_df(df, bulan_filter) if bulan_filter else df
    df_filtered = sort_bulan(df_filtered)
    
    # --- Prepare Chart Data ---
    fig_omzet = df_filtered.groupby("bulan", as_index=False)["omzet"].sum()
    fig_jumlah = df_filtered.groupby("bulan", as_index=False)["jumlah"].sum()
    
    # --- Grafik Omzet & Jumlah Produk side by side ---
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("<div class='metric-card'><p class='section-title'>📈 Grafik Omzet per Bulan</p></div>", unsafe_allow_html=True)
        fig1 = px.line(
            sort_bulan(fig_omzet, "bulan"),
            x="bulan",
            y="omzet",
            markers=True
        )
        fig1.update_traces(
            line=dict(color='#4B0082', width=3),
            marker=dict(size=8, color='#4B0082')
        )
        fig1.update_layout(
            margin=dict(l=10, r=10, t=10, b=10),
            plot_bgcolor='#1f1f1f',
            paper_bgcolor='#1f1f1f',
            font=dict(color='white'),
            xaxis=dict(color='white', gridcolor='gray'),
            yaxis=dict(color='white', gridcolor='gray'),
            title_font=dict(size=18, color='white')
        )
        st.plotly_chart(fig1, use_container_width=True)
    
    with col2:
        st.markdown("<div class='metric-card'><p class='section-title'>📊 Grafik Jumlah Produk</p></div>", unsafe_allow_html=True)
        fig2 = px.bar(
            sort_bulan(fig_jumlah, "bulan"),
            x="bulan",
            y="jumlah",
            color_discrete_sequence=['#4B0082']
        )
        fig2.update_layout(
            margin=dict(l=10, r=10, t=10, b=10),
            plot_bgcolor='#1f1f1f',
            paper_bgcolor='#1f1f1f',
            font=dict(color='white'),
            xaxis=dict(color='white', gridcolor='gray'),
            yaxis=dict(color='white', gridcolor='gray'),
            title_font=dict(size=18, color='white')
        )
        st.plotly_chart(fig2, use_container_width=True)
    
    # --- Pie Chart & Data Tersaring side by side ---
    col3, col4 = st.columns(2)
    
    with col3:
        st.markdown("<div class='metric-card'><p class='section-title'>🧩 Proporsi Omzet</p></div>", unsafe_allow_html=True)
        fig3 = px.pie(
            df_filtered,
            names="bulan",
            values="omzet",
            color_discrete_sequence=px.colors.sequential.Purples
        )
        fig3.update_layout(
            margin=dict(l=10, r=10, t=10, b=10),
            plot_bgcolor='#1f1f1f',
            paper_bgcolor='#1f1f1f',
            font=dict(color='white'),
            title_font=dict(size=18, color='white')
        )
        st.plotly_chart(fig3, use_container_width=True)
    
    with col4:
        st.markdown("<div class='metric-card'><p class='section-title'>📄 Data Tersaring</p></div>", unsafe_allow_html=True)
        st.dataframe(df_filtered, use_container_width=True)
    
elif selected == "Data Pesanan":
    st.title("📦 Kelola Data Pesanan (MySQL)")
    df = load_data_sql()
    df = sort_bulan(df)
    
    st.subheader("Data Pesanan")
    st.dataframe(df, use_container_width=True)
    
    # TAMBAH DATA
    st.markdown("---")
    st.subheader("➕ Tambah Pesanan")
    with st.form("add_form", clear_on_submit=True):
        no_pesanan = st.text_input("No Pesanan")
        pesanan = st.text_input("Pesanan")
        jumlah = st.number_input("Jumlah", min_value=0)
        omzet = st.number_input("Omzet", min_value=0)
        catatan = st.text_input("Catatan")
        bulan = st.selectbox("Bulan", [
            "Januari","Februari","Maret","April","Mei","Juni","Juli",
            "Agustus","September","Oktober","November","Desember"
        ])
        submit = st.form_submit_button("Simpan")
    
    if submit:
        try:
            crud.insert_data(no_pesanan, pesanan, jumlah, omzet, catatan, bulan)
            st.success("Data tersimpan ke database.")
            st.rerun()
        except Exception as e:
            st.error(f"Gagal menyimpan: {e}")
    
   # --- EDIT DATA (FINAL FIX) ---
    st.markdown("---")
    st.subheader("✏️ Edit / Hapus")
    df = load_data_sql()

    if df.empty:
        st.info("Tidak ada data.")
    else:
        ids = df["id"].tolist()
        colA, colB = st.columns(2)

        # =============================
        #     PERBAIKAN EDIT MODE
        # =============================
        if "edit_mode" not in st.session_state:
            st.session_state.edit_mode = False
            st.session_state.edit_id = None

        # ----------- EDIT ------------
        with colA:
            sel_id = st.selectbox("Pilih ID untuk Edit", ids)

            if st.button("✏️ Edit Mode"):
                st.session_state.edit_mode = True
                st.session_state.edit_id = sel_id
                st.rerun()

            # Jika tombol edit ditekan → tampilkan FORM EDIT
            if st.session_state.edit_mode and st.session_state.edit_id == sel_id:

                row = df[df["id"] == sel_id].iloc[0]

                with st.form("edit_form"):
                    no_pesanan2 = st.text_input("No Pesanan", value=row["no_pesanan"])
                    pesanan2 = st.text_input("Pesanan", value=row["pesanan"])
                    jumlah2 = st.number_input("Jumlah", min_value=0, value=int(row["jumlah"]))
                    omzet2 = st.number_input("Omzet", min_value=0, value=int(row["omzet"]))
                    catatan2 = st.text_input("Catatan", value=row["catatan"])

                    bulan_options = [
                        "Januari","Februari","Maret","April","Mei","Juni",
                        "Juli","Agustus","September","Oktober","November","Desember"
                    ]
                    bulan2 = st.selectbox(
                        "Bulan",
                        bulan_options,
                        index=bulan_options.index(row["bulan"]) if row["bulan"] in bulan_options else 0
                    )

                    ok = st.form_submit_button("Update")

                if ok:
                    crud.update_data(
                        sel_id,
                        no_pesanan2,
                        pesanan2,
                        jumlah2,
                        omzet2,
                        catatan2,
                        bulan2
                    )
                    st.success("✔ Data berhasil diperbarui!")

                    # reset state
                    st.session_state.edit_mode = False
                    st.session_state.edit_id = None
                    st.rerun()
                    
            # --- DELETE ---
            with colB:
                del_id = st.selectbox("Pilih ID untuk Hapus", ids, key="del")
                if st.button("🗑 Hapus"):
                    try:
                        crud.delete_data(del_id)
                        st.success("Terhapus.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Gagal hapus: {e}")

        st.markdown("---")
        st.subheader("📤 Import Data Pesanan dari Excel/CSV")

        uploaded_file = st.file_uploader("Upload file Excel (.xlsx) atau CSV (.csv)", type=["xlsx","csv"])

        if uploaded_file is not None:
            try:
                # baca file sesuai ekstensi
                if uploaded_file.name.lower().endswith(".csv"):
                    df_excel = pd.read_csv(uploaded_file)
                else:
                    df_excel = pd.read_excel(uploaded_file)

                st.write("**Preview file** (5 baris pertama)")
                st.dataframe(df_excel.head(), use_container_width=True)

                required_cols = ["no_pesanan", "pesanan", "jumlah", "omzet", "catatan", "bulan"]

                # validasi kolom
                missing = [c for c in required_cols if c not in df_excel.columns]
                if missing:
                    st.error(f"Kolom berikut masih hilang: {missing}. Gunakan template atau ubah header kolom sesuai.")
                else:
                    # optional: konversi tipe
                    df_excel["jumlah"] = pd.to_numeric(df_excel["jumlah"], errors="coerce").fillna(0).astype(int)
                    df_excel["omzet"] = pd.to_numeric(df_excel["omzet"], errors="coerce").fillna(0).astype(float)
                    # bersihkan whitespace di kolom string
                    for c in ["no_pesanan","pesanan","catatan","bulan"]:
                        df_excel[c] = df_excel[c].astype(str).str.strip()

                    st.info(f"File valid — {len(df_excel)} baris siap diimport.")

                    # opsi untuk hindari duplikasi berdasarkan no_pesanan
                    dedup_option = st.checkbox("Abaikan baris dengan no_pesanan yang sudah ada di database", value=True)

                    if st.button("➡️ Import ke Database"):
                        inserted = 0
                        failed = 0
                        total = len(df_excel)

                        # ambil daftar existing no_pesanan bila dedup aktif
                        existing_nos = set()
                        if dedup_option:
                            try:
                                df_existing = load_data_sql()
                                existing_nos = set(df_existing["no_pesanan"].astype(str).tolist())
                            except Exception:
                                existing_nos = set()

                        with st.spinner("Mengimpor data..."):
                            progress = st.progress(0)
                            for i, row in df_excel.iterrows():
                                try:
                                    if dedup_option and str(row["no_pesanan"]) in existing_nos:
                                        # skip jika sudah ada
                                        failed += 1
                                    else:
                                        # panggil fungsi insert_data dari crud
                                        crud.insert_data(
                                            row["no_pesanan"],
                                            row["pesanan"],
                                            int(row["jumlah"]),
                                            float(row["omzet"]),
                                            row["catatan"],
                                            row["bulan"]
                                        )
                                        inserted += 1
                                except Exception as e:
                                    # catat gagal tapi lanjut
                                    failed += 1
                                    # optional: log error ke console
                                    print("Import row error:", e)
                                progress.progress(int((i+1)/total*100))

                        st.success(f"Import selesai — Berhasil: {inserted}, Dilewati/Gagal: {failed}")
                        st.rerun()

            except Exception as e:
                st.error(f"Gagal memproses file: {e}")
    
elif selected == "Katalog":
    st.title("📘 Katalog Produk")
    pdf_path = "assets/katalog/katalog_moker.pdf"
    if os.path.exists(pdf_path):
        with open(pdf_path,"rb") as f:
            pdf_bytes = f.read()
        st.download_button("📥 Download Katalog (PDF)", data=pdf_bytes, file_name="katalog_moker.pdf", mime="application/pdf")
        st.markdown("**Preview**")
        st.markdown(f'<iframe src="data:application/pdf;base64,{pdf_bytes.encode("base64") if False else ""}" width="100%" height="600"></iframe>', unsafe_allow_html=True)
    else:
        st.info("Tidak menemukan file katalog pada assets/katalog/katalog_moker.pdf")

elif selected == "Pengaturan":
    st.title("⚙ Pengaturan")
    st.info("Upload logo atau ubah konfigurasi DB jika perlu.")
    logo = st.file_uploader("Upload logo", type=["png","jpg","jpeg"])
    if logo:
        os.makedirs("assets", exist_ok=True)
        p = os.path.join("assets", "logo_moker.png")
        with open(p,"wb") as f:
            f.write(logo.getbuffer())
        st.success("Logo disimpan.")
