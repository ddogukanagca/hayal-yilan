import unittest

import numpy as np

from ayarlar import ELMA, GOZ, KARE, LAVANTA, NANE
from cizim import buyut, kare_ciz, plan_ciz
from okuma import BAS, BOS, GOVDE, YEM, hucreleri_oku, kizil_mi

GOVDE_ORNEK = [(5, 5), (4, 5), (3, 5), (3, 6)]


def beklenen_turler(govde, yem):
    turler = np.full((12, 12), BOS)
    for x, y in govde:
        turler[y, x] = GOVDE
    turler[govde[0][1], govde[0][0]] = BAS
    turler[yem[1], yem[0]] = YEM
    return turler


def rastgele_yilan(rastgele, boy):
    """Kendine değmeden yürüyen rastgele bir yılan ve boş bir hücrede yem."""
    while True:
        govde = [tuple(int(s) for s in rastgele.integers(0, 12, 2))]
        while len(govde) < boy:
            x, y = govde[-1]
            yollar = [(x + a, y + b) for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0))]
            yollar = [k for k in yollar if k not in govde and 0 <= min(k) and max(k) < 12]
            if not yollar:
                break
            govde.append(yollar[rastgele.integers(len(yollar))])
        if len(govde) == boy:
            bos = [(x, y) for x in range(12) for y in range(12) if (x, y) not in govde]
            return govde, bos[rastgele.integers(len(bos))]


class CizimTesti(unittest.TestCase):
    def test_boyut_ve_renkler(self):
        kare = kare_ciz(GOVDE_ORNEK, (9, 2))
        self.assertEqual(kare.shape, (KARE, KARE, 3))
        self.assertEqual(kare.dtype, np.uint8)
        self.assertEqual(tuple(kare[20, 20]), NANE)          # başın kenarı (hücre 5,5)
        self.assertEqual(tuple(kare[21, 21]), GOZ)           # başın ortası
        self.assertEqual(tuple(kare[24, 12]), LAVANTA)       # kuyruk (hücre 3,6)
        self.assertEqual(tuple(kare[8, 36]), ELMA)           # yem (hücre 9,2)

    def test_coklu_buyutme_tekli_ile_ayni(self):
        planlar = np.stack([plan_ciz(GOVDE_ORNEK, (9, 2)), plan_ciz(GOVDE_ORNEK, (0, 11), True)])
        for tek, plan in zip(buyut(planlar), planlar):
            np.testing.assert_array_equal(tek, buyut(plan))


class OkumaTesti(unittest.TestCase):
    def test_cizilen_aynen_okunur(self):
        rastgele = np.random.default_rng(1)
        for _ in range(200):
            govde, yem = rastgele_yilan(rastgele, int(rastgele.integers(3, 40)))
            np.testing.assert_array_equal(hucreleri_oku(kare_ciz(govde, yem)),
                                          beklenen_turler(govde, yem))

    def test_biraz_bozuk_kare_de_okunur(self):
        rastgele = np.random.default_rng(2)
        for _ in range(100):
            govde, yem = rastgele_yilan(rastgele, 15)
            kare = kare_ciz(govde, yem) + rastgele.normal(0, 10, (KARE, KARE, 3))
            np.testing.assert_array_equal(hucreleri_oku(kare), beklenen_turler(govde, yem))
            self.assertFalse(kizil_mi(kare))

    def test_birden_cok_kare(self):
        kareler = np.stack([kare_ciz(GOVDE_ORNEK, (9, 2)), kare_ciz(GOVDE_ORNEK, (1, 1))])
        np.testing.assert_array_equal(hucreleri_oku(kareler)[1], beklenen_turler(GOVDE_ORNEK, (1, 1)))

    def test_soluk_yem_yem_sayilmaz(self):
        kare = kare_ciz(GOVDE_ORNEK, (9, 2)).astype(float)
        zemin = kare[0, 0]
        kare[8:12, 36:40] = 0.3 * np.array(ELMA) + 0.7 * zemin
        self.assertEqual(hucreleri_oku(kare)[2, 9], BOS)

    def test_kizil(self):
        rastgele = np.random.default_rng(3)
        for boy in (3, 20, 60):
            govde, yem = rastgele_yilan(rastgele, boy)
            self.assertFalse(kizil_mi(kare_ciz(govde, yem)))
            self.assertTrue(kizil_mi(kare_ciz(govde, yem, carpti=True)))


if __name__ == "__main__":
    unittest.main()
