# SİNYAL LAB

Endüstriyel sensör verilerinde (sıcaklık, basınç, titreşim) anomali tespiti için geliştirilen Flask, yalın HTML/CSS ve Plotly.js tabanlı veri analitiği ve makine öğrenimi prototipi.

---

## Özet (TR)

**SİNYAL LAB**, endüstriyel ekipmanlardan elde edilen sıcaklık, basınç ve titreşim sinyallerini işleyerek olağandışı sapmaları tespit etmeyi amaçlayan bir üniversite projesidir. Uygulama; Flask arka ucu, Hareketli Z-Skoru ve Isolation Forest modelleri ile Plotly.js etkileşimli grafikleri üzerinden sade bir teknik analiz arayüzü sunar.

## Summary (EN)

**SİNYAL LAB** is a Flask, plain HTML/CSS, and Plotly.js prototype developed for anomaly detection on industrial sensor signals (temperature, pressure, and vibration). It combines Moving Z-Score and Isolation Forest models with interactive visualizations and CSV report export.

---

## Klasör Yapısı

```text
sinyal_lab/
|-- kaynak/
|   |-- __init__.py             # Çekirdek paket dosyası
|   |-- veri_uretici.py         # Sentetik sensör verisi ve yapay sapma üretimi
|   |-- anomali_modelleri.py    # Hareketli Z-Skoru, Isolation Forest ve metrikler
|   |-- rapor_olusturucu.py     # Anomali filtreleme ve UTF-8 BOM CSV dışa aktarımı
|-- sablonlar/
|   |-- anasayfa.html           # Ana web arayüz şablonu
|-- statik/
|   |-- stil.css                # Açık ve mat teknik arayüz stili
|   |-- arayuz.js               # Fetch API, Plotly.js grafik ve sekme mantığı
|-- uygulama.py                 # Flask sunucusu ve REST uç noktaları
|-- requirements.txt            # Proje bağımlılıkları
|-- README.md                   # Proje dokümantasyonu
```

---

## Kurulum ve Çalıştırma

1. **Sanal ortam oluşturun:**

   ```bash
   python -m venv sanal_ortam
   ```

2. **Sanal ortamı etkinleştirin:**

   • Windows (PowerShell):
   ```powershell
   .\sanal_ortam\Scripts\Activate.ps1
   ```

   • macOS / Linux:
   ```bash
   source sanal_ortam/bin/activate
   ```

3. **Gerekli paketleri yükleyin:**

   ```bash
   pip install -r requirements.txt
   ```

4. **Flask sunucusunu başlatın:**

   ```bash
   python uygulama.py
   ```

5. Tarayıcıdan `http://127.0.0.1:5000` adresini açın.
