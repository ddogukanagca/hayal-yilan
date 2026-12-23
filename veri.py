"""Oyuncuya yılan oynatıp eğitim verisi toplar. Dosya ve ekran bilmez.

Kareler oyun oyun arka arkaya durur. i. kare için:
  plan[i]  karenin küçük hali (bkz. cizim.py)
  oyun[i]  hangi oyuna ait
  olay[i]  bu kareye gelirken ne oldu: ILK, NORMAL, YEDI, CARPMA
  tus[i]   bu karede basılan tuş; i+1. kare onun sonucudur. Oyunun son karesinde TUS_YOK."""

import random

import numpy as np

from ayarlar import IZGARA, RASTGELE_ORANLARI, EN_COK_ADIM
from cizim import plan_ciz
from oyun import Oyun, NORMAL as ADIM_NORMAL, YEM_YEDI, CARPTI
from oyuncu import Oyuncu, TUSLAR

ILK, NORMAL, YEDI, CARPMA = 0, 1, 2, 3
OLAYLAR = {ADIM_NORMAL: NORMAL, YEM_YEDI: YEDI, CARPTI: CARPMA}
TUS_YOK = 255


def oyun_oyna(oyun, oyuncu, en_cok_adim=EN_COK_ADIM):
    """Bir oyunu baştan sona oynar: (planlar, tuşlar, olaylar)."""
    planlar, tuslar, olaylar = [plan_ciz(oyun.govde, oyun.yem)], [], [ILK]
    while not oyun.bitti and len(tuslar) < en_cok_adim:
        tus = oyuncu.tus_sec(oyun)
        oyun.yon_degistir(TUSLAR[tus])
        sonuc = oyun.adim()
        tuslar.append(tus)
        olaylar.append(OLAYLAR[sonuc])
        planlar.append(plan_ciz(oyun.govde, oyun.yem, carpti=sonuc == CARPTI))
    return planlar, tuslar + [TUS_YOK], olaylar


def topla(kare_sayisi, ilk_tohum, beyin):
    """En az kare_sayisi kadar kare toplar (son oyun yarım bırakılmaz)."""
    planlar, tuslar, olaylar, oyunlar = [], [], [], []
    tohum = ilk_tohum
    while len(planlar) < kare_sayisi:
        oran = random.Random(f"oran-{tohum}").choice(RASTGELE_ORANLARI)
        oyuncu = Oyuncu(beyin, rastgele_orani=oran, tohum=f"oyuncu-{tohum}")
        p, t, o = oyun_oyna(Oyun(IZGARA, tohum=tohum), oyuncu)
        planlar += p
        tuslar += t
        olaylar += o
        oyunlar += [tohum] * len(p)
        tohum += 1
    return {
        "plan": np.stack(planlar),
        "tus": np.array(tuslar, np.uint8),
        "olay": np.array(olaylar, np.uint8),
        "oyun": np.array(oyunlar, np.int32),
    }
