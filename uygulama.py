"""SİNYAL LAB — Flask tabanlı sensör anomali analiz sunucusu."""

from flask import Flask, Response, jsonify, render_template, request

from kaynak.anomali_modelleri import (
    hareketli_z_skoru_tespit,
    isolation_forest_tespit,
    model_performans_hesapla,
)
from kaynak.rapor_olusturucu import anomali_tablosu_hazirla, csv_bayt_olustur
from kaynak.veri_uretici import sentetik_sensor_verisi_uret


SENSOR_BILGILERI = {
    "sicaklik": ("Sıcaklık", "°C"),
    "basinc": ("Basınç", "bar"),
    "titresim": ("Titreşim", "mm/s"),
}

OZELLIK_SUTUNLARI = ["sicaklik", "basinc", "titresim"]

uygulama = Flask(__name__, template_folder="sablonlar", static_folder="statik")


def parametreleri_cozumle(istek_verisi):
    """İstemciden gelen JSON parametrelerini doğrular ve güvenli aralıklara çeker.

    Parametreler:
        istek_verisi (dict): İstemciden gönderilen ham parametre sözlüğü.

    Döndürür:
        dict: Doğrulanmış analiz parametreleri sözlüğü.
    """
    sensor = str(istek_verisi.get("sensor", "sicaklik"))
    if sensor not in SENSOR_BILGILERI:
        sensor = "sicaklik"

    def tam_sayi_sinirla(anahtar, varsayilan, alt, ust):
        try:
            deger = int(istek_verisi.get(anahtar, varsayilan))
        except (TypeError, ValueError):
            deger = varsayilan
        return max(alt, min(ust, deger))

    def ondalik_sinirla(anahtar, varsayilan, alt, ust):
        try:
            deger = float(istek_verisi.get(anahtar, varsayilan))
        except (TypeError, ValueError):
            deger = varsayilan
        return max(alt, min(ust, deger))

    return {
        "sensor": sensor,
        "satir_sayisi": tam_sayi_sinirla("satir_sayisi", 1000, 500, 3000),
        "sapma_sayisi": tam_sayi_sinirla("sapma_sayisi", 25, 5, 100),
        "sapma_orani": ondalik_sinirla("sapma_orani", 0.025, 0.01, 0.15),
        "pencere_boyutu": tam_sayi_sinirla("pencere_boyutu", 30, 10, 120),
        "esik_degeri": ondalik_sinirla("esik_degeri", 3.0, 1.5, 4.5),
        "rastgelelik_tohumu": tam_sayi_sinirla("rastgelelik_tohumu", 42, 0, 99999),
    }


def analiz_verisi_hesapla(parametreler):
    """Verilen parametrelerle sentetik sensör verisi üretir ve her iki modeli çalıştırır.

    Parametreler:
        parametreler (dict): Doğrulanmış analiz parametreleri.

    Döndürür:
        pd.DataFrame: Sensör ölçümleri ve her iki modelin anomali çıktılarını içeren tablo.
    """
    ham_veri = sentetik_sensor_verisi_uret(
        satir_sayisi=parametreler["satir_sayisi"],
        sapma_sayisi=parametreler["sapma_sayisi"],
        rastgelelik_tohumu=parametreler["rastgelelik_tohumu"],
    )

    z_sonuc = hareketli_z_skoru_tespit(
        veri_cercevesi=ham_veri,
        sutun_adi=parametreler["sensor"],
        pencere_boyutu=parametreler["pencere_boyutu"],
        esik_degeri=parametreler["esik_degeri"],
    )

    tam_sonuc = isolation_forest_tespit(
        veri_cercevesi=z_sonuc,
        ozellik_sutunlari=OZELLIK_SUTUNLARI,
        sapma_orani=parametreler["sapma_orani"],
        rastgelelik_tohumu=parametreler["rastgelelik_tohumu"],
    )

    return tam_sonuc


@uygulama.route("/", methods=["GET"])
def anasayfa():
    """Ana web arayüz şablonunu döndürür."""
    return render_template("anasayfa.html")


@uygulama.route("/api/analiz", methods=["POST"])
def api_analiz():
    """Sensör analizi çalıştırır ve grafik, metrik ile anomali kayıtlarını JSON döndürür."""
    istek_verisi = request.get_json(silent=True) or {}
    parametreler = parametreleri_cozumle(istek_verisi)
    sonuc = analiz_verisi_hesapla(parametreler)

    sensor = parametreler["sensor"]
    sensor_etiketi, birim = SENSOR_BILGILERI[sensor]

    # Model performans metriklerini ve ortak tespit sayısını hesapla
    z_metrik = model_performans_hesapla(sonuc["gercek_anomali"], sonuc["z_anomali"])
    if_metrik = model_performans_hesapla(sonuc["gercek_anomali"], sonuc["if_anomali"])
    ortak_tespit = int(
        ((sonuc["z_anomali"] == 1) & (sonuc["if_anomali"] == 1)).sum()
    )

    # Zaman damgalarını Plotly.js ve tablo için ISO benzeri metin biçimine çevir
    zaman_serisi = sonuc["zaman_damgasi"].dt.strftime("%Y-%m-%d %H:%M")
    z_satirlar = sonuc[sonuc["z_anomali"] == 1]
    if_satirlar = sonuc[sonuc["if_anomali"] == 1]

    # Anomali tablosunu hazırla ve JSON uyumlu kayıt listesine dönüştür
    anomali_tablosu = anomali_tablosu_hazirla(sonuc)
    if not anomali_tablosu.empty:
        anomali_tablosu["zaman_damgasi"] = anomali_tablosu[
            "zaman_damgasi"
        ].dt.strftime("%Y-%m-%d %H:%M")

    kayit_listesi = anomali_tablosu[
        [
            "zaman_damgasi",
            "sicaklik",
            "basinc",
            "titresim",
            "z_skoru",
            "if_skoru",
            "tespit_kaynagi",
        ]
    ].to_dict(orient="records")

    yanit = {
        "sensor": sensor,
        "sensor_etiketi": sensor_etiketi,
        "birim": birim,
        "ozet": {
            "toplam_kayit": int(len(sonuc)),
            "z_skoru_tespit": int(z_metrik["toplam_tespit"]),
            "if_tespit": int(if_metrik["toplam_tespit"]),
            "ortak_tespit": ortak_tespit,
        },
        "grafik": {
            "zaman": zaman_serisi.tolist(),
            "deger": sonuc[sensor].tolist(),
            "z_zaman": z_satirlar["zaman_damgasi"]
            .dt.strftime("%Y-%m-%d %H:%M")
            .tolist(),
            "z_deger": z_satirlar[sensor].tolist(),
            "if_zaman": if_satirlar["zaman_damgasi"]
            .dt.strftime("%Y-%m-%d %H:%M")
            .tolist(),
            "if_deger": if_satirlar[sensor].tolist(),
        },
        "metrikler": {
            "z_skoru": z_metrik,
            "isolation_forest": if_metrik,
        },
        "anomali_kayitlari": kayit_listesi,
    }

    return jsonify(yanit)


@uygulama.route("/api/rapor-indir", methods=["POST"])
def api_rapor_indir():
    """Seçili parametrelerle oluşturulan anomali tablosunu CSV dosyası olarak döndürür."""
    istek_verisi = request.get_json(silent=True) or {}
    parametreler = parametreleri_cozumle(istek_verisi)
    sonuc = analiz_verisi_hesapla(parametreler)

    anomali_tablosu = anomali_tablosu_hazirla(sonuc)
    csv_verisi = csv_bayt_olustur(anomali_tablosu)

    return Response(
        csv_verisi,
        mimetype="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": "attachment; filename=sinyal_lab_anomali_raporu.csv"
        },
    )


if __name__ == "__main__":
    uygulama.run(debug=True, host="127.0.0.1", port=5000)
