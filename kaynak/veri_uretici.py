"""Endüstriyel sensör verileri için sentetik zaman serisi üretici modülü."""

import numpy as np
import pandas as pd


def sentetik_sensor_verisi_uret(
    satir_sayisi=1000,
    sapma_sayisi=25,
    rastgelelik_tohumu=42,
):
    """Sıcaklık, basınç ve titreşim kanallarından oluşan sentetik sensör verisi üretir.

    Parametreler:
        satir_sayisi (int): Üretilecek toplam gözlem (dakika) sayısı.
        sapma_sayisi (int): Veriye enjekte edilecek yapay anomali noktası sayısı.
        rastgelelik_tohumu (int): Tekrarlanabilir sonuçlar için rastgele sayı tohumu.

    Döndürür:
        pd.DataFrame: Zaman damgası, sensör ölçümleri ve gerçek anomali etiketlerini içeren tablo.
    """
    uretici = np.random.default_rng(rastgelelik_tohumu)

    # 1 dakikalık sabit örnekleme aralığıyla zaman damgası dizisi oluştur
    zaman_damgasi = pd.date_range(
        start="2025-01-01 00:00:00",
        periods=satir_sayisi,
        freq="1min",
    )
    zaman_adimi = np.arange(satir_sayisi)

    # Sıcaklık kanalı: ~65 °C baz değer, sinüzoidal çevrim ve Gauss gürültüsü
    sicaklik = (
        65.0
        + 2.5 * np.sin(2.0 * np.pi * zaman_adimi / 180.0)
        + uretici.normal(0.0, 0.6, size=satir_sayisi)
    )

    # Basınç kanalı: ~5.2 bar baz değer, zamanla hafif yükselen trend ve Gauss gürültüsü
    basinc = (
        5.2
        + np.linspace(0.0, 0.25, satir_sayisi)
        + uretici.normal(0.0, 0.08, size=satir_sayisi)
    )

    # Titreşim kanalı: ~2.1 mm/s baz değer, düşük genlikli dalga ve Gauss gürültüsü
    titresim = (
        2.1
        + 0.18 * np.sin(2.0 * np.pi * zaman_adimi / 60.0)
        + uretici.normal(0.0, 0.12, size=satir_sayisi)
    )

    # Yapay sapmaların enjekte edileceği noktaları seç ve etiket dizisini hazırla
    gercek_anomali = np.zeros(satir_sayisi, dtype=int)
    gecerli_sapma_sayisi = max(0, min(sapma_sayisi, satir_sayisi))

    if gecerli_sapma_sayisi > 0:
        sapma_indeksleri = uretici.choice(
            satir_sayisi,
            size=gecerli_sapma_sayisi,
            replace=False,
        )

        # Her seçili noktada ani sıçrama (+1) veya ani düşüş (-1) uygula
        for indeks in sapma_indeksleri:
            yon = uretici.choice([-1.0, 1.0])
            sicaklik[indeks] += yon * uretici.uniform(8.0, 15.0)
            basinc[indeks] += yon * uretici.uniform(0.9, 1.8)
            titresim[indeks] += yon * uretici.uniform(1.0, 1.7)
            gercek_anomali[indeks] = 1

    # Fiziksel tutarlılık için titreşim değerinin sıfırın altına düşmesini engelle
    titresim = np.clip(titresim, 0.05, None)

    veri_cercevesi = pd.DataFrame(
        {
            "zaman_damgasi": zaman_damgasi,
            "sicaklik": np.round(sicaklik, 3),
            "basinc": np.round(basinc, 3),
            "titresim": np.round(titresim, 3),
            "gercek_anomali": gercek_anomali,
        }
    )

    return veri_cercevesi
