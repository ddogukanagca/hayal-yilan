r"""Veriden örnek kareleri yan yana koyup ekran\veri-ornegi.png olarak kaydeder.

Üst sıra: yem yenen an. Alt sıra: çarpılan an.  Çalıştırma:  py ornek.py"""

import os

import numpy as np
from PIL import Image

from cizim import buyut
from veri import CARPMA, ILK, YEDI
from veri_kontrol import yukle

KAC_KARE = 6
BUYUTME = 5
BOSLUK = 12
ZEMIN = (0x1C, 0x1E, 0x26)


def serit(kareler):
    """Kareleri büyütüp yan yana koyar."""
    boy = kareler[0].shape[0] * BUYUTME
    resim = Image.new("RGB", (len(kareler) * (boy + BOSLUK) + BOSLUK, boy + BOSLUK), ZEMIN)
    for i, kare in enumerate(kareler):
        buyuk = Image.fromarray(kare).resize((boy, boy), Image.NEAREST)
        resim.paste(buyuk, (BOSLUK + i * (boy + BOSLUK), BOSLUK))
    return resim


def an_bul(veri, olay, sonra):
    """Olayın olduğu ilk uygun anı bulur; kareler tek bir oyundan olmalı."""
    for i in np.flatnonzero(veri["olay"] == olay):
        bas = i + sonra - KAC_KARE + 1
        if bas >= 0 and i + sonra < len(veri["oyun"]) and i - bas >= 2 \
                and veri["oyun"][bas] == veri["oyun"][i + sonra] and ILK not in veri["olay"][bas:i]:
            return buyut(veri["plan"][bas:i + sonra + 1])
    raise ValueError("uygun an yok")


def main():
    veri = yukle("dogrulama")
    ust, alt = serit(an_bul(veri, YEDI, sonra=2)), serit(an_bul(veri, CARPMA, sonra=0))
    resim = Image.new("RGB", (ust.width, ust.height + alt.height + BOSLUK), ZEMIN)
    resim.paste(ust, (0, 0))
    resim.paste(alt, (0, ust.height))
    os.makedirs("ekran", exist_ok=True)
    resim.save(os.path.join("ekran", "veri-ornegi.png"))


if __name__ == "__main__":
    main()
