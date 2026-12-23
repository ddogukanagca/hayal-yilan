"""Veri için yılanı oynatan oyuncu. Oyuna bakar, basılacak tuşu (yönü) söyler.

Kararı ogrenen-yilan projesinde eğitilmiş Q tablosu verir. Arada bir rastgele
hamle yapar: hep iyi oynasaydı veride çarpma görünmezdi."""

import json
import random

from ayarlar import TERS_TUS_ORANI
from oyun import YUKARI, ASAGI, SOLA, SAGA, SOL, DUZ, SAG, sola_don, saga_don

TUSLAR = [YUKARI, ASAGI, SOLA, SAGA]      # tuşun numarası bu listedeki sırasıdır


def beyin_yukle(yol):
    """Q tablosunu okur: durum -> [Sol, Düz, Sağ puanı]."""
    with open(yol, encoding="utf-8") as dosya:
        puan = json.load(dosya)["puan"]
    return {tuple(int(harf) for harf in yazi): puanlar for yazi, puanlar in puan.items()}


class Oyuncu:
    def __init__(self, beyin, rastgele_orani=0.0, ters_orani=TERS_TUS_ORANI, tohum=None):
        self.beyin = beyin
        self.rastgele_orani = rastgele_orani
        self.ters_orani = ters_orani
        self.rastgele = random.Random(tohum)

    def karar(self, oyun):
        """SOL, DUZ ya da SAG."""
        if self.rastgele.random() < self.rastgele_orani:
            return self.rastgele.choice([SOL, DUZ, SAG])
        puanlar = self.beyin.get(tuple(oyun.gorus()), [0.0, 0.0, 0.0])
        en_yuksek = max(puanlar)
        return self.rastgele.choice([k for k in (SOL, DUZ, SAG) if puanlar[k] == en_yuksek])

    def tus_sec(self, oyun):
        """Basılacak tuşun numarası (TUSLAR içindeki sırası)."""
        karar = self.karar(oyun)
        if karar == SOL:
            yon = sola_don(oyun.yon)
        elif karar == SAG:
            yon = saga_don(oyun.yon)
        elif self.rastgele.random() < self.ters_orani:
            yon = (-oyun.yon[0], -oyun.yon[1])     # oyun bunu yok sayar, yılan düz gider
        else:
            yon = oyun.yon
        return TUSLAR.index(yon)
