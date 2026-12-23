r"""Üretilen veriyi denetler ve özetini yazar.

Çalıştırma:  py veri_kontrol.py"""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from ayarlar import BOLUMLER, IZGARA, VERI_KLASORU
from cizim import buyut
from denetci import Denetci
from okuma import GOVDE, YEM, hucreleri_oku
from oyun import Oyun
from veri import CARPMA, ILK, TUS_YOK, YEDI


def yukle(ad):
    with np.load(os.path.join(VERI_KLASORU, ad + ".npz")) as dosya:
        return {anahtar: dosya[anahtar] for anahtar in dosya.files}


def kural_hatalari(veri):
    """Her oyunu yalnız karelerine bakarak kural denetçisinden geçirir: [(kare no, hatalar)]."""
    bulunan = []
    denetci = None
    for i, (plan, olay) in enumerate(zip(veri["plan"], veri["olay"])):
        kare = buyut(plan)
        if olay == ILK:
            oyun = Oyun(IZGARA)
            y, x = np.argwhere(hucreleri_oku(kare) == YEM)[0]
            oyun.yem = (int(x), int(y))
            denetci = Denetci(oyun)
        elif denetci:
            hatalar = denetci.bak(int(veri["tus"][i - 1]), kare)
            if hatalar:
                bulunan.append((i, hatalar))
                denetci = None                 # ilk hatadan sonrası anlamlı değil
    return bulunan


def parcala(veri, adet):
    """Veriyi oyunları bölmeden parçalara ayırır (parçalar aynı anda denetlenebilsin diye)."""
    ilkler = np.flatnonzero(veri["olay"] == ILK)
    sinirlar = [int(p[0]) for p in np.array_split(ilkler, adet) if len(p)] + [len(veri["olay"])]
    return [{ad: dizi[a:b] for ad, dizi in veri.items()}
            for a, b in zip(sinirlar[:-1], sinirlar[1:])]


def adimlar(veri):
    """Her adımın özeti: önceki kare + basılan tuş (aynı adımları bulmak için)."""
    var = np.flatnonzero(veri["tus"] != TUS_YOK)
    return [veri["plan"][i].tobytes() + bytes([veri["tus"][i]]) for i in var]


def ozet(veri):
    plan, olay = veri["plan"], veri["olay"]
    adim = np.flatnonzero(olay != ILK)
    ayni = np.mean([(buyut(plan[p]) == buyut(plan[p - 1])).all(-1).mean()
                    for p in np.array_split(adim, max(1, len(adim) // 1000))])
    boy = np.concatenate([(hucreleri_oku(buyut(p)) == GOVDE).sum((1, 2)) + 1
                          for p in np.array_split(plan[olay != CARPMA], max(1, len(plan) // 1000))])
    return (f"  yem yenen adım %{100 * np.mean(olay[adim] == YEDI):.1f}, "
            f"çarpılan adım %{100 * np.mean(olay[adim] == CARPMA):.2f}\n"
            f"  yılan boyu ortalama {boy.mean():.1f}, karelerin %95'inde en çok "
            f"{np.percentile(boy, 95):.0f}, en uzun {boy.max()}\n"
            f"  iki kare arasında hiç değişmeyen piksel %{100 * ayni:.1f}")


def main():
    egitim_adimlari = None
    isci = min(8, os.cpu_count() or 1)
    havuz = ProcessPoolExecutor(isci)
    for ad in BOLUMLER:
        veri = yukle(ad)
        print(f"{ad}: {len(veri['tus'])} kare, {len(np.unique(veri['oyun']))} oyun")
        ozet_isi = havuz.submit(ozet, veri)          # denetimle aynı anda hesaplanır
        hatali = sum(len(h) for h in havuz.map(kural_hatalari, parcala(veri, isci)))
        print(ozet_isi.result())
        print(f"  kural hatası olan oyun: {hatali}", flush=True)
        hepsi = adimlar(veri)
        if egitim_adimlari is None:
            egitim_adimlari = set(hepsi)
        else:
            gorulen = np.mean([a in egitim_adimlari for a in hepsi])
            print(f"  eğitimde aynısı olan adım: %{100 * gorulen:.1f}", flush=True)
    havuz.shutdown()


if __name__ == "__main__":
    main()
