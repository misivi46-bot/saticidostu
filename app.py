import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import datetime, timedelta

# --- SAYFA AYARLARI ---
st.set_page_config(page_title="SatıcıDostu.ai", page_icon="🛡️", layout="wide")

# --- CSS İLE GÖRSEL DÜZENLEMELER ---
st.markdown("""
    <style>
    .main {background-color: #f8f9fa;}
    h1 {color: #2c3e50;}
    h2 {color: #34495e;}
    .stMetric {background-color: white; padding: 15px; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);}
    </style>
""", unsafe_allow_html=True)

# --- SANAL VERİ ÜRETİCİ (Test İçin) ---
@st.cache_data
def load_mock_data():
    np.random.seed(42)
    products = ['Siyah Oversize Tişört', 'Slim Fit Keten Pantolon', 'Kablosuz Kulaklık V2', 'Ergonomik Mouse', 'Yoga Matı']
    reasons = ['Beden Uymadı', 'Fikrimden Caydım (Yasa)', 'Hasarlı Teslimat', 'Görselden Farklı', 'Kargo Gecikmesi']
    cities = ['İstanbul', 'Ankara', 'İzmir', 'Bursa', 'Antalya', 'Diyarbakır', 'Elazığ']
    
    data = []
    for _ in range(500): # 500 siparişlik test verisi
        is_returned = np.random.choice([True, False], p=[0.18, 0.82]) # %18 iade oranı
        product = np.random.choice(products)
        price = np.random.randint(200, 1500)
        
        row = {
            'Sipariş Tarihi': datetime.today() - timedelta(days=np.random.randint(1, 90)),
            'Ürün Adı': product,
            'Satış Fiyatı (TL)': price,
            'Şehir': np.random.choice(cities),
            'Durum': 'İade Edildi' if is_returned else 'Teslim Edildi',
            'İade Sebebi': np.random.choice(reasons) if is_returned else '-',
            'İade Kargo Maliyeti (TL)': np.random.randint(45, 85) if is_returned else 0,
            'Müşteri Risk Skoru': np.random.randint(1, 100)
        }
        data.append(row)
    return pd.DataFrame(data)

df = load_mock_data()

# --- YAN MENÜ (SIDEBAR) ---
st.sidebar.title("🛡️ SatıcıDostu.ai")
st.sidebar.markdown("KOBİ'ler İçin Akıllı İade ve Zarar Yönetimi")
st.sidebar.divider()
menu = st.sidebar.radio("Menü", ["📊 Genel Bakış (Zarar Analizi)", "🔍 Müşteri Risk Sorgulama", "🤖 Yapay Zeka Aksiyon Planı"])
st.sidebar.divider()
st.sidebar.info("💡 SatıcıDostu.ai, yeni iade yasası kapsamındaki zararınızı minimize etmek için verilerinizi analiz eder.")

# --- 1. MENÜ: GENEL BAKIŞ ---
if menu == "📊 Genel Bakış (Zarar Analizi)":
    st.title("📊 İade Zarar Analizi Motoru")
    st.markdown("Son 90 günlük operasyonel verileriniz üzerinden kargo ve iade zararınız analiz ediliyor.")
    
    # Temel Metrikler (Üst Panel)
    col1, col2, col3, col4 = st.columns(4)
    toplam_siparis = len(df)
    iade_sayisi = len(df[df['Durum'] == 'İade Edildi'])
    toplam_zarar = df['İade Kargo Maliyeti (TL)'].sum()
    iade_orani = (iade_sayisi / toplam_siparis) * 100

    col1.metric("Toplam Sipariş", f"{toplam_siparis} Adet")
    col2.metric("İade Edilen", f"{iade_sayisi} Adet", f"%{iade_orani:.1f} İade Oranı", delta_color="inverse")
    col3.metric("Kargo Zararı (Sadece İade)", f"₺{toplam_zarar:,.0f}", "- Net Zarar", delta_color="inverse")
    col4.metric("Riskli Müşteri Oranı", "%12", "Takip Gerektiriyor", delta_color="inverse")

    st.divider()

    # Grafikler
    col_chart1, col_chart2 = st.columns(2)
    
    with col_chart1:
        st.subheader("Ürün Bazlı İade Dağılımı")
        iade_df = df[df['Durum'] == 'İade Edildi']
        fig1 = px.bar(iade_df['Ürün Adı'].value_counts().reset_index(), 
                      x='count', y='Ürün Adı', orientation='h',
                      labels={'count':'İade Adedi', 'Ürün Adı':'Ürünler'},
                      color='count', color_continuous_scale='Reds')
        st.plotly_chart(fig1, use_container_width=True)

    with col_chart2:
        st.subheader("En Sık Karşılaşılan İade Sebepleri")
        fig2 = px.pie(iade_df, names='İade Sebebi', hole=0.4, color_discrete_sequence=px.colors.qualitative.Pastel)
        st.plotly_chart(fig2, use_container_width=True)

# --- 2. MENÜ: MÜŞTERİ RİSK SORGULAMA ---
elif menu == "🔍 Müşteri Risk Sorgulama":
    st.title("🔍 Akıllı Sipariş Onayı (Risk Motoru)")
    st.markdown("Siparişi kargolamadan önce müşterinin geçmiş alışkanlıklarını analiz edin.")
    
    st.text_input("Müşteri Telefon Numarası veya Sipariş No Giriniz:", placeholder="05XX XXX XX XX")
    
    if st.button("Riski Analiz Et"):
        with st.spinner('Platform veritabanları taranıyor...'):
            st.warning("⚠️ **Yüksek İade Riski Tespit Edildi!**")
            col1, col2 = st.columns(2)
            col1.metric("Müşteri Risk Skoru", "84 / 100")
            col2.markdown("""
            **Tavsiye Edilen Aksiyon:**
            * Ürünü kargolamadan önce müşteriyi arayıp "Beden/Ölçü" onayı alın.
            * Paketi kapatırken fotoğraf çekin ve WhatsApp üzerinden müşteriye iletin.
            """)

# --- 3. MENÜ: YAPAY ZEKA AKSİYON PLANI ---
elif menu == "🤖 Yapay Zeka Aksiyon Planı":
    st.title("🤖 SatıcıDostu AI Tavsiyeleri")
    st.markdown("Verileriniz incelendi. Zararınızı durdurmak için atmanız gereken acil adımlar:")
    
    st.error("**1. 'Siyah Oversize Tişört' İadeleri Kontrolden Çıktı!**\n\nBu üründeki iadelerin %60'ı 'Beden Uymadı' sebebiyle gerçekleşiyor. Ürün açıklamasına *'Kalıplar geniştir, 1 beden küçük almanız tavsiye edilir'* uyarısını acilen ekleyin. Sadece bu hamle aylık 1.200 TL kargo tasarrufu sağlayabilir.")
    st.warning("**2. Kargo Hasar Tutanakları Eksik!**\n\n'Hasarlı Teslimat' sebebiyle son 1 ayda 3.400 TL zarar ettiniz. Yurtiçi Kargo ile anlaşmanızı gözden geçirin veya paketleme malzemelerinde (patpat naylon) kalınlığı artırın.")
    st.success("**3. Sorunsuz Ürün Fırsatı**\n\n'Ergonomik Mouse' ürününüzde iade oranı %0.5. Bu ürünün reklam bütçesini artırarak kârlılığınızı maksimize edebilirsiniz.")
