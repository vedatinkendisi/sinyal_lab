/* SİNYAL LAB — İstemci tarafı veri akışı, Plotly.js çizimi ve sekme yönetimi */

let sonAnalizVerisi = null;
let gecikmeZamanlayici = null;

/**
 * Sol kontrol panelindeki tüm analiz parametrelerini nesne olarak toplar.
 */
function parametreleriTopla() {
  return {
    sensor: document.getElementById("sensor-secimi").value,
    satir_sayisi: parseInt(document.getElementById("satir-sayisi").value, 10),
    sapma_sayisi: parseInt(document.getElementById("sapma-sayisi").value, 10),
    rastgelelik_tohumu: parseInt(document.getElementById("rastgelelik-tohumu").value, 10) || 42,
    sapma_orani: parseFloat(document.getElementById("sapma-orani").value),
    pencere_boyutu: parseInt(document.getElementById("pencere-boyutu").value, 10),
    esik_degeri: parseFloat(document.getElementById("esik-degeri").value),
  };
}

/**
 * Kaydırıcıların yanındaki sayısal etiketleri anlık değerlerle günceller.
 */
function kaydiriciEtiketleriniGuncelle() {
  document.getElementById("satir-sayisi-deger").textContent =
    document.getElementById("satir-sayisi").value;
  document.getElementById("sapma-sayisi-deger").textContent =
    document.getElementById("sapma-sayisi").value;
  document.getElementById("sapma-orani-deger").textContent =
    parseFloat(document.getElementById("sapma-orani").value).toFixed(3);
  document.getElementById("pencere-boyutu-deger").textContent =
    document.getElementById("pencere-boyutu").value;
  document.getElementById("esik-degeri-deger").textContent =
    parseFloat(document.getElementById("esik-degeri").value).toFixed(1);
}

/**
 * Seçili grafik işaretçi gösterim modunu döndürür.
 */
function aktifGosterimModunuAl() {
  const secili = document.querySelector('input[name="gosterim_modu"]:checked');
  return secili ? secili.value : "her_iki";
}

/**
 * Üst satırdaki 4 özet metrik kutusunu günceller.
 */
function ozetKartlariniGuncelle(ozet) {
  document.getElementById("metrik-toplam").textContent = ozet.toplam_kayit;
  document.getElementById("metrik-z").textContent = ozet.z_skoru_tespit;
  document.getElementById("metrik-if").textContent = ozet.if_tespit;
  document.getElementById("metrik-ortak").textContent = ozet.ortak_tespit;
}

/**
 * Ana zaman serisi ve anomali işaretçileri grafiğini Plotly.js ile çizer.
 */
function zamanSerisiGrafiginiCiz(veri) {
  const mod = aktifGosterimModunuAl();
  const grafik = veri.grafik;

  document.getElementById("grafik-basligi").textContent =
    `${veri.sensor_etiketi} (${veri.birim}) — Zaman Serisi Analizi`;

  const seriler = [
    {
      x: grafik.zaman,
      y: grafik.deger,
      type: "scatter",
      mode: "lines",
      name: `${veri.sensor_etiketi} Sinyali`,
      line: { color: "#2563EB", width: 1.5 },
    },
  ];

  if (mod === "her_iki" || mod === "yalnizca_z") {
    seriler.push({
      x: grafik.z_zaman,
      y: grafik.z_deger,
      type: "scatter",
      mode: "markers",
      name: "Hareketli Z-Skoru",
      marker: {
        color: "#D97706",
        symbol: "triangle-up-open",
        size: 11,
        line: { color: "#D97706", width: 2 },
      },
    });
  }

  if (mod === "her_iki" || mod === "yalnizca_if") {
    seriler.push({
      x: grafik.if_zaman,
      y: grafik.if_deger,
      type: "scatter",
      mode: "markers",
      name: "Isolation Forest",
      marker: {
        color: "#DC2626",
        symbol: "circle",
        size: 6,
        opacity: 0.9,
      },
    });
  }

  const yerlesim = {
    paper_bgcolor: "#FFFFFF",
    plot_bgcolor: "#FFFFFF",
    font: { color: "#1F2937", size: 12 },
    hovermode: "x unified",
    margin: { l: 55, r: 20, t: 32, b: 44 },
    legend: {
      orientation: "h",
      yanchor: "bottom",
      y: 1.02,
      xanchor: "left",
      x: 0,
    },
    xaxis: {
      title: "Zaman",
      tickformat: "%d.%m %H:%M",
      gridcolor: "#E5E7EB",
      gridwidth: 1,
      zeroline: false,
    },
    yaxis: {
      title: `${veri.sensor_etiketi} (${veri.birim})`,
      gridcolor: "#E5E7EB",
      gridwidth: 1,
      zeroline: false,
    },
  };

  Plotly.react("zaman-serisi-grafigi", seriler, yerlesim, {
    responsive: true,
    displaylogo: false,
  });
}

/**
 * Model karşılaştırma tablosunu ve yan yana çubuk grafiği günceller.
 */
function modelKarsilastirmasiniGuncelle(metrikler) {
  const z = metrikler.z_skoru;
  const ifm = metrikler.isolation_forest;
  const govde = document.getElementById("metrik-tablo-govdesi");

  const satirlar = [
    { ad: "Hareketli Z-Skoru", veri: z },
    { ad: "Isolation Forest", veri: ifm },
  ];

  govde.replaceChildren();
  for (const satir of satirlar) {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${satir.ad}</td>
      <td class="sayisal">${satir.veri.kesinlik.toFixed(4)}</td>
      <td class="sayisal">${satir.veri.duyarlilik.toFixed(4)}</td>
      <td class="sayisal">${satir.veri.f1_skoru.toFixed(4)}</td>
      <td class="sayisal">${satir.veri.toplam_tespit}</td>
    `;
    govde.appendChild(tr);
  }

  const metrikAdlari = ["Kesinlik", "Duyarlılık", "F1 Skoru"];
  const zDegerleri = [z.kesinlik, z.duyarlilik, z.f1_skoru];
  const ifDegerleri = [ifm.kesinlik, ifm.duyarlilik, ifm.f1_skoru];

  const seriler = [
    {
      name: "Hareketli Z-Skoru",
      x: metrikAdlari,
      y: zDegerleri,
      type: "bar",
      marker: { color: "#D97706" },
      text: zDegerleri.map((v) => v.toFixed(2)),
      textposition: "outside",
    },
    {
      name: "Isolation Forest",
      x: metrikAdlari,
      y: ifDegerleri,
      type: "bar",
      marker: { color: "#DC2626" },
      text: ifDegerleri.map((v) => v.toFixed(2)),
      textposition: "outside",
    },
  ];

  const yerlesim = {
    barmode: "group",
    paper_bgcolor: "#FFFFFF",
    plot_bgcolor: "#FFFFFF",
    font: { color: "#1F2937", size: 12 },
    margin: { l: 44, r: 16, t: 32, b: 36 },
    legend: {
      orientation: "h",
      yanchor: "bottom",
      y: 1.02,
      xanchor: "left",
      x: 0,
    },
    xaxis: { showgrid: false },
    yaxis: {
      title: "Skor",
      range: [0, 1.22],
      gridcolor: "#E5E7EB",
      gridwidth: 1,
      zeroline: false,
    },
  };

  Plotly.react("karsilastirma-grafigi", seriler, yerlesim, {
    responsive: true,
    displayModeBar: false,
  });
}

/**
 * Tespit kaynağına göre uygun etiket sınıfını döndürür.
 */
function kaynakSinifiAl(kaynak) {
  if (kaynak === "Her Iki Model") {
    return "kaynak-etiket kaynak-ortak";
  }
  if (kaynak === "Yalnizca Z-Skoru") {
    return "kaynak-etiket kaynak-z";
  }
  return "kaynak-etiket kaynak-if";
}

/**
 * Tespit edilen anomali kayıtlarını tabloya yazar.
 */
function anomaliTablosunuGuncelle(kayitlar) {
  const govde = document.getElementById("anomali-tablo-govdesi");
  const bilgi = document.getElementById("kayit-sayisi-bilgisi");
  bilgi.textContent = `Toplam ${kayitlar.length} anomali kaydı listeleniyor`;

  govde.replaceChildren();

  if (kayitlar.length === 0) {
    const tr = document.createElement("tr");
    const td = document.createElement("td");
    td.colSpan = 7;
    td.className = "bos-satir";
    td.textContent = "Mevcut parametrelerle tespit edilen anomali kaydı bulunamadı.";
    tr.appendChild(td);
    govde.appendChild(tr);
    return;
  }

  for (const kayit of kayitlar) {
    const tr = document.createElement("tr");

    const hucreler = [
      { metin: kayit.zaman_damgasi, sayisal: false },
      { metin: Number(kayit.sicaklik).toFixed(3), sayisal: true },
      { metin: Number(kayit.basinc).toFixed(3), sayisal: true },
      { metin: Number(kayit.titresim).toFixed(3), sayisal: true },
      { metin: Number(kayit.z_skoru).toFixed(4), sayisal: true },
      { metin: Number(kayit.if_skoru).toFixed(4), sayisal: true },
    ];

    for (const hucre of hucreler) {
      const td = document.createElement("td");
      if (hucre.sayisal) {
        td.className = "sayisal";
      }
      td.textContent = hucre.metin;
      tr.appendChild(td);
    }

    const kaynakTd = document.createElement("td");
    const etiket = document.createElement("span");
    etiket.className = kaynakSinifiAl(kayit.tespit_kaynagi);
    etiket.textContent = kayit.tespit_kaynagi;
    kaynakTd.appendChild(etiket);
    tr.appendChild(kaynakTd);

    govde.appendChild(tr);
  }
}

/**
 * Arka uç /api/analiz uç noktasına istek atarak tüm arayüzü yeniler.
 */
async function analiziCalistir() {
  const durum = document.getElementById("durum-bilgisi");
  durum.textContent = "Hesaplanıyor...";

  try {
    const yanit = await fetch("/api/analiz", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(parametreleriTopla()),
    });

    if (!yanit.ok) {
      throw new Error(`Sunucu hatası: ${yanit.status}`);
    }

    const veri = await yanit.json();
    sonAnalizVerisi = veri;

    ozetKartlariniGuncelle(veri.ozet);
    zamanSerisiGrafiginiCiz(veri);
    modelKarsilastirmasiniGuncelle(veri.metrikler);
    anomaliTablosunuGuncelle(veri.anomali_kayitlari);

    durum.textContent = "Güncel";
  } catch (hata) {
    durum.textContent = "Bağlantı hatası";
    console.error("Analiz isteği başarısız oldu:", hata);
  }
}

/**
 * Kaydırıcı hareketlerinde gereksiz istekleri önlemek için analizi kısa gecikmeyle tetikler.
 */
function gecikmeliAnalizTetikle() {
  kaydiriciEtiketleriniGuncelle();
  clearTimeout(gecikmeZamanlayici);
  gecikmeZamanlayici = setTimeout(analiziCalistir, 180);
}

/**
 * Geçerli parametrelerle /api/rapor-indir üzerinden CSV dosyasını indirir.
 */
async function raporIndir() {
  const dugme = document.getElementById("rapor-indir-dugmesi");
  dugme.disabled = true;

  try {
    const yanit = await fetch("/api/rapor-indir", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(parametreleriTopla()),
    });

    if (!yanit.ok) {
      throw new Error(`İndirme hatası: ${yanit.status}`);
    }

    const dosyaVerisi = await yanit.blob();
    const geciciBaglanti = URL.createObjectURL(dosyaVerisi);
    const baglanti = document.createElement("a");
    baglanti.href = geciciBaglanti;
    baglanti.download = "sinyal_lab_anomali_raporu.csv";
    document.body.appendChild(baglanti);
    baglanti.click();
    baglanti.remove();
    URL.revokeObjectURL(geciciBaglanti);
  } catch (hata) {
    console.error("CSV raporu indirilemedi:", hata);
  } finally {
    dugme.disabled = false;
  }
}

/**
 * Alt bölümdeki erişilebilir sekme geçişlerini ve klavye gezintisini yapılandırır.
 */
function sekmeleriHazirla() {
  const sekmeler = [
    {
      dugme: document.getElementById("sekme-dugme-karsilastirma"),
      panel: document.getElementById("panel-karsilastirma"),
    },
    {
      dugme: document.getElementById("sekme-dugme-kayitlar"),
      panel: document.getElementById("panel-kayitlar"),
    },
  ];

  function sekmeSec(seciliIndeks) {
    sekmeler.forEach((oge, indeks) => {
      const aktif = indeks === seciliIndeks;
      oge.dugme.setAttribute("aria-selected", String(aktif));
      oge.dugme.tabIndex = aktif ? 0 : -1;
      oge.panel.hidden = !aktif;
    });

    if (seciliIndeks === 0 && sonAnalizVerisi) {
      Plotly.Plots.resize("karsilastirma-grafigi");
    }
  }

  sekmeler.forEach((oge, indeks) => {
    oge.dugme.addEventListener("click", () => sekmeSec(indeks));
    oge.dugme.addEventListener("keydown", (olay) => {
      if (olay.key === "ArrowRight" || olay.key === "ArrowLeft") {
        olay.preventDefault();
        const sonraki = (indeks + 1) % sekmeler.length;
        sekmeSec(sonraki);
        sekmeler[sonraki].dugme.focus();
      }
    });
  });
}

/**
 * Sayfa yüklendiğinde olay dinleyicilerini bağlar ve ilk analizi başlatır.
 */
document.addEventListener("DOMContentLoaded", () => {
  kaydiriciEtiketleriniGuncelle();
  sekmeleriHazirla();

  const kaydiriciIdleri = [
    "satir-sayisi",
    "sapma-sayisi",
    "sapma-orani",
    "pencere-boyutu",
    "esik-degeri",
  ];
  for (const id of kaydiriciIdleri) {
    document.getElementById(id).addEventListener("input", gecikmeliAnalizTetikle);
  }

  document.getElementById("sensor-secimi").addEventListener("change", analiziCalistir);
  document.getElementById("rastgelelik-tohumu").addEventListener("change", analiziCalistir);
  document.getElementById("rapor-indir-dugmesi").addEventListener("click", raporIndir);

  const radyoDugmeleri = document.querySelectorAll('input[name="gosterim_modu"]');
  for (const radyo of radyoDugmeleri) {
    radyo.addEventListener("change", () => {
      if (sonAnalizVerisi) {
        zamanSerisiGrafiginiCiz(sonAnalizVerisi);
      }
    });
  }

  analiziCalistir();
});
