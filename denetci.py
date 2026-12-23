"""Kural denetçisi: çizilen kare yılan oyununun kurallarına uyuyor mu?

Oyunun gerçek kurallarını içinde yürütür ve her karede 'olması gereken' ile
'çizilen'i karşılaştırır. Tek serbest şey yeni yemin yeri: oyunda rastgele
olduğu için kurala uyan her yer kabul edilir ve denetçi o yeri takip eder.

İlk hatadan sonraki sonuçlar anlamlı değildir; hata çıkınca durulur."""

import copy

import numpy as np

from okuma import BAS, GOVDE, YEM, hucreleri_oku, kizil_mi
from oyun import CARPTI, YEM_YEDI
from oyuncu import TUSLAR

# Hata adları
BITMEDI = "çarptı ama oyun bitmedi"
ERKEN_BITTI = "çarpmadan bitti"
BAS_SAYISI = "tek baş yok"
BAS_YERI = "baş yanlış yerde"
GOVDE_BOYU = "gövde boyu yanlış"
GOVDE_YERI = "gövde yanlış yerde"
YEM_SAYISI = "yem sayısı yanlış"
YEM_YERI = "yem yer değiştirdi"


def _yerler(turler, tur):
    return [(int(x), int(y)) for y, x in np.argwhere(turler == tur)]


class Denetci:
    def __init__(self, oyun):
        self.oyun = copy.deepcopy(oyun)      # verilen oyuna dokunmaz

    def bak(self, tus, kare):
        """Tuşa basıldıktan sonra çizilen kareye bakar, hata listesi döndürür (boşsa doğru)."""
        oyun = self.oyun
        oyun.yon_degistir(TUSLAR[tus])
        sonuc = oyun.adim()
        kizil = bool(kizil_mi(kare))
        if sonuc == CARPTI:
            return [] if kizil else [BITMEDI]
        if kizil:
            return [ERKEN_BITTI]

        turler = hucreleri_oku(kare)
        return (self._bas_hatasi(_yerler(turler, BAS))
                + self._govde_hatasi(_yerler(turler, GOVDE))
                + self._yem_hatasi(_yerler(turler, YEM), sonuc == YEM_YEDI))

    def _bas_hatasi(self, baslar):
        if len(baslar) != 1:
            return [BAS_SAYISI]
        return [] if baslar[0] == self.oyun.govde[0] else [BAS_YERI]

    def _govde_hatasi(self, parcalar):
        beklenen = self.oyun.govde[1:]
        if len(parcalar) != len(beklenen):
            return [GOVDE_BOYU]
        return [] if set(parcalar) == set(beklenen) else [GOVDE_YERI]

    def _yem_hatasi(self, yemler, yeni_yem):
        if self.oyun.yem is None:            # tahta doldu: yem olmamalı
            return [YEM_SAYISI] if yemler else []
        if len(yemler) != 1:
            return [YEM_SAYISI]
        if yeni_yem:
            self.oyun.yem = yemler[0]        # yeri serbest: çizileni takip et
        return [] if yemler[0] == self.oyun.yem else [YEM_YERI]
