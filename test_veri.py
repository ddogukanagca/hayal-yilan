import unittest

import numpy as np

from ayarlar import BEYIN_DOSYASI
from oyuncu import Oyuncu, TUSLAR, beyin_yukle
from oyun import Oyun, SAGA, SOLA
from veri import CARPMA, ILK, TUS_YOK, topla
from veri_kontrol import kural_hatalari, parcala

BEYIN = beyin_yukle(BEYIN_DOSYASI)


class OyuncuTesti(unittest.TestCase):
    def test_ters_tus(self):
        oyun = Oyun(12, tohum=1)
        oyun.yem = (11, 6)                                # yem tam önde: düz gitmeli
        self.assertEqual(TUSLAR[Oyuncu(BEYIN, ters_orani=0).tus_sec(oyun)], SAGA)
        self.assertEqual(TUSLAR[Oyuncu(BEYIN, ters_orani=1).tus_sec(oyun)], SOLA)


class VeriTesti(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.veri = topla(3000, 0, BEYIN)

    def test_ayni_tohum_ayni_veri(self):
        tekrar = topla(3000, 0, BEYIN)
        for ad in self.veri:
            np.testing.assert_array_equal(self.veri[ad], tekrar[ad])

    def test_oyun_sinirlari(self):
        oyun, tus, olay = self.veri["oyun"], self.veri["tus"], self.veri["olay"]
        ilk = np.r_[True, oyun[1:] != oyun[:-1]]
        son = np.r_[ilk[1:], True]
        np.testing.assert_array_equal(ilk, olay == ILK)
        np.testing.assert_array_equal(son, tus == TUS_YOK)
        self.assertTrue(son[olay == CARPMA].all())        # çarpmadan sonra kare yok

    def test_parcalar_oyunlari_bolmez(self):
        parcalar = parcala(self.veri, 4)
        self.assertEqual(len(parcalar), 4)
        self.assertTrue(all(p["olay"][0] == ILK for p in parcalar))
        np.testing.assert_array_equal(np.concatenate([p["tus"] for p in parcalar]),
                                      self.veri["tus"])

    def test_gercek_oyunda_kural_hatasi_yok(self):
        self.assertEqual(kural_hatalari(self.veri), [])

    def test_bozuk_veride_hata_bulunur(self):
        bozuk = {ad: d.copy() for ad, d in self.veri.items()}
        bozuk["plan"][5] = bozuk["plan"][4]               # bir kareyi öncekinin kopyası yap
        self.assertTrue(kural_hatalari(bozuk))


if __name__ == "__main__":
    unittest.main()
