r"""Eğitim, doğrulama ve sınav verisini üretip veri\ klasörüne yazar.

Çalıştırma:  py veri_uret.py"""

import os
import time

import numpy as np

from ayarlar import BEYIN_DOSYASI, BOLUMLER, VERI_KLASORU
from oyuncu import beyin_yukle
from veri import topla


def main():
    os.makedirs(VERI_KLASORU, exist_ok=True)
    beyin = beyin_yukle(BEYIN_DOSYASI)
    for ad, (kare_sayisi, ilk_tohum) in BOLUMLER.items():
        basla = time.time()
        veri = topla(kare_sayisi, ilk_tohum, beyin)
        yol = os.path.join(VERI_KLASORU, ad + ".npz")
        np.savez_compressed(yol, **veri)
        print(f"{ad}: {len(veri['tus'])} kare, {len(np.unique(veri['oyun']))} oyun, "
              f"{os.path.getsize(yol) / 1e6:.1f} MB, {time.time() - basla:.0f} saniye", flush=True)


if __name__ == "__main__":
    main()
