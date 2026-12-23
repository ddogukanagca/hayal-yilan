import unittest

import denetci as d
from cizim import kare_ciz
from denetci import Denetci
from oyun import Oyun, YUKARI
from oyuncu import TUSLAR

YUKARI_TUS, ASAGI_TUS, SOL_TUS, SAG_TUS = range(4)


def yeni_oyun(yem=(0, 0)):
    oyun = Oyun(12, tohum=1)      # gövde (6,6) (5,6) (4,6), sağa gidiyor
    oyun.yem = yem
    return oyun


class DenetciTesti(unittest.TestCase):
    def bak(self, govde, yem, tus=SAG_TUS, oyun=None, carpti=False):
        return Denetci(oyun or yeni_oyun()).bak(tus, kare_ciz(govde, yem, carpti))

    def test_dogru_adim(self):
        self.assertEqual(self.bak([(7, 6), (6, 6), (5, 6)], (0, 0)), [])

    def test_ters_tus_yok_sayilir(self):
        self.assertEqual(self.bak([(7, 6), (6, 6), (5, 6)], (0, 0), tus=SOL_TUS), [])

    def test_kopyalanan_kare_yakalanir(self):
        self.assertIn(d.BAS_YERI, self.bak([(6, 6), (5, 6), (4, 6)], (0, 0)))

    def test_yanlis_yon(self):
        self.assertIn(d.BAS_YERI, self.bak([(6, 5), (6, 6), (5, 6)], (0, 0)))

    def test_iki_bas(self):
        kare = kare_ciz([(7, 6), (6, 6), (5, 6)], (0, 0))
        kare[24:28, 24:28] = kare[24:28, 28:32]          # başı bir hücre sola da kopyala
        self.assertIn(d.BAS_SAYISI, Denetci(yeni_oyun()).bak(SAG_TUS, kare))

    def test_govde_boyu(self):
        self.assertEqual(self.bak([(7, 6), (6, 6)], (0, 0)), [d.GOVDE_BOYU])
        self.assertEqual(self.bak([(7, 6), (6, 6), (5, 6), (4, 6)], (0, 0)), [d.GOVDE_BOYU])

    def test_kopuk_govde(self):
        self.assertEqual(self.bak([(7, 6), (6, 6), (2, 6)], (0, 0)), [d.GOVDE_YERI])

    def test_yem_hatalari(self):
        govde = [(7, 6), (6, 6), (5, 6)]
        self.assertEqual(self.bak(govde, None), [d.YEM_SAYISI])
        self.assertEqual(self.bak(govde, (3, 3)), [d.YEM_YERI])
        kare = kare_ciz(govde, (0, 0))
        kare[40:44, 40:44] = kare[0:4, 0:4]              # ikinci yem
        self.assertEqual(Denetci(yeni_oyun()).bak(SAG_TUS, kare), [d.YEM_SAYISI])

    def test_yeni_yem_her_yerde_olabilir_ve_takip_edilir(self):
        uzun = [(7, 6), (6, 6), (5, 6), (4, 6)]
        for yer in ((11, 11), (0, 3)):
            denetci = Denetci(yeni_oyun(yem=(7, 6)))
            self.assertEqual(denetci.bak(SAG_TUS, kare_ciz(uzun, yer)), [])
            sonraki = [(8, 6), (7, 6), (6, 6), (5, 6)]
            self.assertEqual(denetci.bak(SAG_TUS, kare_ciz(sonraki, yer)), [])

    def test_yem_yiyince_uzamazsa_ya_da_yem_cikmazsa(self):
        self.assertIn(d.GOVDE_BOYU, self.bak([(7, 6), (6, 6), (5, 6)], (1, 1),
                                             oyun=yeni_oyun(yem=(7, 6))))
        self.assertEqual(self.bak([(7, 6), (6, 6), (5, 6), (4, 6)], None,
                                  oyun=yeni_oyun(yem=(7, 6))), [d.YEM_SAYISI])

    def test_carpma(self):
        oyun = yeni_oyun()
        oyun.govde = [(6, 0), (6, 1), (6, 2)]            # üst duvara dayalı
        oyun.yon = YUKARI
        self.assertEqual(self.bak(oyun.govde, (0, 0), YUKARI_TUS, oyun, carpti=True), [])
        self.assertEqual(self.bak(oyun.govde, (0, 0), YUKARI_TUS, oyun), [d.BITMEDI])

    def test_erken_bitis(self):
        self.assertEqual(self.bak([(7, 6), (6, 6), (5, 6)], (0, 0), carpti=True), [d.ERKEN_BITTI])

    def test_verilen_oyunu_degistirmez(self):
        oyun = yeni_oyun()
        self.bak([(7, 6), (6, 6), (5, 6)], (0, 0), oyun=oyun)
        self.assertEqual(oyun.govde[0], (6, 6))


if __name__ == "__main__":
    unittest.main()
