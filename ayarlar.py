"""Bütün ayarlar tek yerde: boyutlar, renkler, veri miktarı."""

# Kare (yapay zekanın göreceği resim)
IZGARA = 12                           # 12 x 12 hücre
HUCRE = 4                             # her hücre 4 x 4 piksel
KARE = IZGARA * HUCRE                 # 48 x 48 piksel

# Renkler (R, G, B), 0-255
KARO_A = (0x26, 0x2A, 0x35)           # #262A35 zemin
KARO_B = (0x24, 0x28, 0x33)           # #242833 zemin (dama deseni)
NANE = (0x8E, 0xC5, 0xB2)             # #8EC5B2 yılanın başı
LAVANTA = (0x9D, 0x93, 0xD9)          # #9D93D9 yılanın kuyruğu
ELMA = (0xE3, 0x9A, 0x9A)             # #E39A9A yem
GOZ = (0x1A, 0x1D, 0x26)              # #1A1D26 baştaki koyu nokta
KIZIL = (0xB0, 0x30, 0x38)            # #B03038 çarpınca karenin karıştığı renk
KIZIL_ORANI = 0.65                    # çarpma karesinin ne kadarı kızıl

# Oyuncu: her oyunda bu oranlardan biri seçilir (rastgele hamle yapma ihtimali)
RASTGELE_ORANLARI = (0.0, 0.02, 0.1, 0.3)
TERS_TUS_ORANI = 0.1                  # düz giderken ters yöne basma ihtimali
EN_COK_ADIM = 400                     # bir oyun en fazla kaç adım sürsün
BEYIN_DOSYASI = "yilan_beyni.json"    # ogrenen-yilan projesinde eğitilen Q tablosu

# Veri: üç bölüm ayrı oyunlardan gelir. (kare sayısı, ilk oyunun tohumu)
VERI_KLASORU = "veri"
BOLUMLER = {
    "egitim": (300_000, 0),
    "dogrulama": (20_000, 10_000_000),
    "sinav": (20_000, 20_000_000),
}
