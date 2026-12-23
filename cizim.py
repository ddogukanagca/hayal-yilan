"""Oyunun durumundan kare (resim) çizer. Ekran yok: sayı dizisi döndürür.

İki biçim var:
  plan: 12 x 12 x 6. Her hücrenin kenar rengi (3 sayı) ve orta rengi (3 sayı).
  kare: 48 x 48 x 3. Yapay zekanın göreceği asıl resim.
Bir hücrenin içinde en çok iki renk olduğu için plan karenin kayıpsız küçük halidir.
Diske plan yazılır (8 kat küçük), kullanırken kareye büyütülür."""

import numpy as np

from ayarlar import (IZGARA, HUCRE, KARO_A, KARO_B, NANE, LAVANTA, ELMA, GOZ,
                     KIZIL, KIZIL_ORANI)


def _zemin():
    plan = np.zeros((IZGARA, IZGARA, 6), np.float32)
    for y in range(IZGARA):
        for x in range(IZGARA):
            plan[y, x] = (KARO_A if (x + y) % 2 else KARO_B) * 2   # kenar ve orta aynı renk
    return plan


ZEMIN = _zemin()


def plan_ciz(govde, yem, carpti=False):
    """govde: [(x, y), ...] ilk eleman baş. yem: (x, y) ya da None."""
    plan = ZEMIN.copy()
    if yem is not None:
        plan[yem[1], yem[0]] = ELMA * 2
    nane, lavanta = np.array(NANE * 2), np.array(LAVANTA * 2)
    son = max(1, len(govde) - 1)
    for sira, (x, y) in enumerate(govde):
        oran = sira / son                       # başta 0 (nane), kuyrukta 1 (lavanta)
        plan[y, x] = nane * (1 - oran) + lavanta * oran
    bas_x, bas_y = govde[0]
    plan[bas_y, bas_x, 3:] = GOZ
    if carpti:
        plan = plan * (1 - KIZIL_ORANI) + np.array(KIZIL * 2) * KIZIL_ORANI
    return np.round(plan).astype(np.uint8)


def buyut(plan):
    """Planı kareye çevirir. Tek plan da olur, birçok plan birden de (..., 12, 12, 6)."""
    kare = np.repeat(np.repeat(plan[..., :3], HUCRE, axis=-3), HUCRE, axis=-2)
    orta = np.repeat(np.repeat(plan[..., 3:], HUCRE, axis=-3), HUCRE, axis=-2)
    sira = np.arange(IZGARA * HUCRE) % HUCRE
    ortada = (sira > 0) & (sira < HUCRE - 1)    # hücrenin ortasındaki 2 x 2 piksel
    maske = (ortada[:, None] & ortada[None, :])[..., None]
    return np.where(maske, orta, kare)


def kare_ciz(govde, yem, carpti=False):
    return buyut(plan_ciz(govde, yem, carpti))
