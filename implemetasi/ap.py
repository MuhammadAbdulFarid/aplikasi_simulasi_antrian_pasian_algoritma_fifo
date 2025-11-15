import streamlit as st
import pandas as pd
import random
import sys
import os

# --- Fungsi Inti Simulasi Antrian FIFO ---
def simulasi_antrian_fifo(data_pasien):
    """
    Mensimulasikan sistem antrian Single     streamlit run d:/jurnal/implemetasi/ap.py    streamlit run d:/jurnal/implemetasi/ap.py    streamlit run d:/jurnal/implemetasi/ap.pyChannel (FIFO)
    """
    data_pasien = data_pasien.sort_values(by='Arrival Time').reset_index(drop=True)

    hasil_simulasi = []
    waktu_server_kosong = 0.0

    for index, row in data_pasien.iterrows():
        no_antrian = row['No. Antrian']
        waktu_kedatangan = row['Arrival Time']
        waktu_pelayanan = row['Service Time']
        
        # 1. Waktu Mulai Pelayanan
        waktu_mulai_layanan = max(waktu_kedatangan, waktu_server_kosong)
        
        # 2. Waiting Time (Wq)
        waktu_tunggu = waktu_mulai_layanan - waktu_kedatangan
        
        # 3. Completion Time (Waktu Selesai)
        waktu_selesai_layanan = waktu_mulai_layanan + waktu_pelayanan
        waktu_server_kosong = waktu_selesai_layanan
        
        # 4. Time in System (W)
        waktu_dalam_sistem = waktu_selesai_layanan - waktu_kedatangan

        hasil_simulasi.append({
            'No. Antrian': no_antrian,
            'Arrival Time (AT)': round(waktu_kedatangan, 2),
            'Service Time (ST)': round(waktu_pelayanan, 2),
            'Start Time': round(waktu_mulai_layanan, 2),
            'Completion Time': round(waktu_selesai_layanan, 2),
            'Waiting Time (Wq)': round(waktu_tunggu, 2),
            'Time in System (W)': round(waktu_dalam_sistem, 2)
        })

    return pd.DataFrame(hasil_simulasi)

# --- FUNGSI UTAMA FRONT-END STREAMLIT ---
st.set_page_config(layout="wide", page_title="Simulasi Antrian FIFO")

st.title("🏥 Aplikasi Simulasi Antrian Pasien - Algoritma FIFO")
st.markdown("Aplikasi interaktif untuk analisis kinerja sistem antrian *Single-Channel* menggunakan data dan atribut dari studi kasus jurnal.")

# --- SIDEBAR: PENGATURAN DATA ---
st.sidebar.header("⚙️ Pengaturan Data Input")

# Radio button untuk memilih mode data (Interaktif)
data_mode = st.sidebar.radio(
    "Pilih Sumber Data:", 
    ("Contoh Data (30 Pasien)", "Input Manual Interaktif")
)

if data_mode == "Contoh Data (30 Pasien)":
    # Contoh Data 30 Pasien
    data_input = pd.DataFrame({
        'No. Antrian': list(range(1, 31)),
        'Arrival Time': [0.0, 2.5, 3.0, 4.5, 5.0, 7.0, 8.0, 10.5, 11.0, 12.0, 14.0, 15.0, 16.5, 17.0, 18.0, 19.5, 20.0, 22.0, 23.0, 24.5, 25.0, 26.0, 27.5, 28.0, 29.0, 30.5, 31.0, 32.5, 33.0, 34.0],
        'Service Time': [5.0, 4.0, 6.0, 3.0, 5.5, 4.5, 7.0, 2.0, 5.0, 3.5, 4.0, 6.0, 3.0, 5.0, 4.0, 6.0, 3.0, 5.0, 4.0, 6.0, 3.0, 5.0, 4.0, 6.0, 3.0, 5.0, 4.0, 6.0, 3.0, 5.0]
    })
    st.sidebar.success(f"Menggunakan {len(data_input)} data pasien.")

else:
    st.sidebar.subheader("Masukkan Data Pasien:")
    # Template untuk input manual
    data_template = pd.DataFrame({
        'No. Antrian': [1, 2, 3, 4, 5],
        'Arrival Time': [0.0, 1.0, 3.0, 4.0, 5.0],
        'Service Time': [5.0, 6.0, 4.0, 8.0, 3.0]
    })
    
    # INTERAKTIF: st.data_editor memungkinkan pengguna mengubah/menambah baris
    data_input = st.sidebar.data_editor(
        data_template,
        num_rows="dynamic", # Mengizinkan penambahan/penghapusan baris
        width='stretch'
    )
    st.sidebar.info("Edit nilai AT/ST dan tambahkan baris untuk simulasi skenario berbeda.")

# --- BAGIAN UTAMA: TAMPILAN DATA INPUT ---
st.subheader("1. Data Antrian Pasien (Input)")
st.dataframe(data_input, width='stretch')

# --- BAGIAN SIMULASI DAN TOMBOL ---
st.markdown("---")
# INTERAKTIF: Tombol yang memicu seluruh perhitungan
if st.button("▶️ Jalankan & Analisis Kinerja Simulasi", type="primary"):
    if not data_input.empty:
        
        # Jalankan simulasi
        df_hasil = simulasi_antrian_fifo(data_input)
        
        # --- TAMPILAN HASIL SIMULASI ---
        st.subheader("2. Atribut Hasil Simulasi per Pasien")
        st.info("Nilai diukur dalam satuan waktu (menit/jam), di mana Waiting Time (Wq) dan Time in System (W) adalah metrik kinerja utama.")
        st.dataframe(df_hasil, width='stretch')

        # --- TAMPILAN METRIK KINERJA (Output Jurnal) ---
        st.subheader("3. Ringkasan Metrik Kinerja Sistem")
        
        total_waktu_tunggu = df_hasil['Waiting Time (Wq)'].sum()
        rata_rata_waktu_tunggu = df_hasil['Waiting Time (Wq)'].mean()
        rata_rata_waktu_sistem = df_hasil['Time in System (W)'].mean()
        
        # Aproksimasi Lq = Total Wq / Total Waktu Simulasi (Rumus Little's Law)
        total_simulasi_time = df_hasil['Completion Time'].max()
        if total_simulasi_time > 0:
            rata_rata_panjang_antrian = total_waktu_tunggu / total_simulasi_time
        else:
            rata_rata_panjang_antrian = 0

        # INTERAKTIF: Menampilkan Metrik Kunci dalam 4 Kolom (Mirip Laporan Jurnal)
        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Pasien (N)", len(df_hasil))
        col2.metric("Rata-rata Waktu Tunggu (Wq)", f"{rata_rata_waktu_tunggu:.2f} menit", "Metrik yang Harus Dioptimalkan")
        col3.metric("Rata-rata Waktu dalam Sistem (W)", f"{rata_rata_waktu_sistem:.2f} menit")
        col4.metric("Rata-rata Panjang Antrian (Lq)", f"{rata_rata_panjang_antrian:.2f} pasien")
        
        st.markdown("---")
        st.subheader("4. Analisis Visual Waktu Tunggu")
        
        # INTERAKTIF: Plot untuk memudahkan analisis visual per pasien
        df_plot = df_hasil[['No. Antrian', 'Waiting Time (Wq)', 'Time in System (W)']].set_index('No. Antrian')
        st.line_chart(df_plot)
        st.caption("Grafik memvisualisasikan tren waktu tunggu dan waktu total dalam sistem untuk setiap nomor antrian.")

    else:
        st.error("Data pasien tidak boleh kosong. Silakan masukkan data atau pilih mode 'Contoh Data'.")