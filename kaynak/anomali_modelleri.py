"""Sensör verilerinde anomali tespiti ve performans değerlendirme modülü."""

import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.metrics import f1_score, precision_score, recall_score


def hareketli_z_skoru_tespit(
    veri_cercevesi,
    sutun_adi,
    pencere_boyutu=30,
    esik_degeri=3.0,
):
    """Hareketli ortalama ve standart sapma kullanarak Z-skoru tabanlı anomali tespiti yapar.

    Parametreler:
        veri_cercevesi (pd.DataFrame): Sensör verilerini içeren veri çerçevesi.
        sutun_adi (str): Z-skoru hesaplanacak sensör sütununun adı.
        pencere_boyutu (int): Hareketli istatistiklerin hesaplanacağı pencere genişliği.
        esik_degeri (float): Anomali kabul edilecek mutlak Z-skoru eşiği.

    Döndürür:
        pd.DataFrame: `z_skoru` ve `z_anomali` sütunları eklenmiş kopya veri çerçevesi.
    """
    sonuc = veri_cercevesi.copy()

    # Belirlenen pencere boyutuna göre hareketli ortalama ve standart sapmayı hesapla
    hareketli_ortalama = (
        sonuc[sutun_adi].rolling(window=pencere_boyutu, min_periods=2).mean()
    )
    hareketli_sapma = (
        sonuc[sutun_adi].rolling(window=pencere_boyutu, min_periods=2).std()
    )

    # Sıfır standart sapma nedeniyle oluşabilecek sıfıra bölünme hatalarını engelle
    guvenli_sapma = hareketli_sapma.replace(0.0, np.nan)
    z_skoru = ((sonuc[sutun_adi] - hareketli_ortalama) / guvenli_sapma).fillna(0.0)

    sonuc["z_skoru"] = np.round(z_skoru, 4)
    sonuc["z_anomali"] = (z_skoru.abs() > esik_degeri).astype(int)

    return sonuc


def isolation_forest_tespit(
    veri_cercevesi,
    ozellik_sutunlari,
    sapma_orani=0.025,
    rastgelelik_tohumu=42,
):
    """Çok değişkenli sensör kanallarında Isolation Forest ile anomali tespiti yapar.

    Parametreler:
        veri_cercevesi (pd.DataFrame): Sensör verilerini içeren veri çerçevesi.
        ozellik_sutunlari (list[str]): Modele girdi olarak verilecek sensör sütun adları.
        sapma_orani (float): Verideki beklenen anomali oranı (contamination).
        rastgelelik_tohumu (int): Modelin tekrarlanabilirliği için rastgele sayı tohumu.

    Döndürür:
        pd.DataFrame: `if_skoru` ve `if_anomali` sütunları eklenmiş kopya veri çerçevesi.
    """
    sonuc = veri_cercevesi.copy()
    ozellik_matrisi = sonuc[ozellik_sutunlari]

    # Isolation Forest modelini eğit ve her gözlem için anomali kararı üret
    model = IsolationForest(
        contamination=sapma_orani,
        random_state=rastgelelik_tohumu,
    )
    tahminler = model.fit_predict(ozellik_matrisi)

    # Karar fonksiyonu ne kadar düşükse gözlem o kadar aykırı kabul edilir
    karar_skorlari = model.decision_function(ozellik_matrisi)

    sonuc["if_skoru"] = np.round(karar_skorlari, 4)
    # Scikit-learn çıktısında -1 anomaliyi, 1 ise normal gözlemi temsil eder
    sonuc["if_anomali"] = (tahminler == -1).astype(int)

    return sonuc


def model_performans_hesapla(gercek_etiketler, tahmin_etiketleri):
    """Gerçek etiketler ile model tahminlerini karşılaştırarak temel metrikleri hesaplar.

    Parametreler:
        gercek_etiketler (array-like): Gerçek anomali etiketleri (0 veya 1).
        tahmin_etiketleri (array-like): Modelin ürettiği anomali tahminleri (0 veya 1).

    Döndürür:
        dict: Kesinlik, duyarlılık, F1 skoru ve toplam tespit sayısını içeren sözlük.
    """
    # Hiç pozitif tahmin yapılmadığında sıfıra bölünme uyarısını önlemek için zero_division=0 kullanılır
    kesinlik = precision_score(gercek_etiketler, tahmin_etiketleri, zero_division=0)
    duyarlilik = recall_score(gercek_etiketler, tahmin_etiketleri, zero_division=0)
    f1_skoru = f1_score(gercek_etiketler, tahmin_etiketleri, zero_division=0)
    toplam_tespit = int(np.sum(np.asarray(tahmin_etiketleri) == 1))

    return {
        "kesinlik": float(kesinlik),
        "duyarlilik": float(duyarlilik),
        "f1_skoru": float(f1_skoru),
        "toplam_tespit": toplam_tespit,
    }
