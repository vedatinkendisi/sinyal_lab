"""Tespit edilen anomalileri özetleme ve dışa aktarma modülü."""

import numpy as np


def anomali_tablosu_hazirla(veri_cercevesi):
    """En az bir model tarafından anomali olarak işaretlenen kayıtları filtreler ve kaynak etiketi ekler.

    Parametreler:
        veri_cercevesi (pd.DataFrame): `z_anomali` ve `if_anomali` sütunlarını içeren tablo.

    Döndürür:
        pd.DataFrame: Yalnızca anomali kayıtlarını ve `tespit_kaynagi` sütununu içeren tablo.
    """
    z_isaretli = veri_cercevesi["z_anomali"] == 1
    if_isaretli = veri_cercevesi["if_anomali"] == 1

    # En az bir modelin işaretlediği satırları ayır
    anomali_tablosu = veri_cercevesi[z_isaretli | if_isaretli].copy()

    # Her kayıt için hangi model veya modellerin uyarı ürettiğini belirle
    kosullar = [
        (anomali_tablosu["z_anomali"] == 1) & (anomali_tablosu["if_anomali"] == 1),
        (anomali_tablosu["z_anomali"] == 1) & (anomali_tablosu["if_anomali"] == 0),
        (anomali_tablosu["z_anomali"] == 0) & (anomali_tablosu["if_anomali"] == 1),
    ]
    etiketler = [
        "Her Iki Model",
        "Yalnizca Z-Skoru",
        "Yalnizca Isolation Forest",
    ]
    anomali_tablosu["tespit_kaynagi"] = np.select(
        kosullar,
        etiketler,
        default="Bilinmiyor",
    )

    return anomali_tablosu.reset_index(drop=True)


def csv_bayt_olustur(tablo):
    """Veri çerçevesini Excel ile uyumlu UTF-8 BOM kodlamalı CSV bayt verisine dönüştürür.

    Parametreler:
        tablo (pd.DataFrame): Dışa aktarılacak tablo.

    Döndürür:
        bytes: UTF-8 BOM (`utf-8-sig`) ile kodlanmış CSV verisi.
    """
    # Türkçe karakterlerin Excel içinde bozulmaması için utf-8-sig (BOM) kodlaması kullanılır
    return tablo.to_csv(index=False).encode("utf-8-sig")
