"""Karenin tersini yapar: resme bakıp hangi hücrede ne olduğunu söyler.

Yapay zekanın çizdiği kare kusursuz olmaz (renkler biraz kayar). Bu yüzden her
hücre için 'hangi renge en yakın?' diye sorulur."""

import numpy as np

from ayarlar import IZGARA, HUCRE, KARO_A, KARO_B, NANE, LAVANTA, ELMA, GOZ

BOS, YEM, BAS, GOVDE = 0, 1, 2, 3

KIZIL_ESIK = 30      # normal karede kırmızı - yeşil farkı ortalama 0 civarı, kızıl karede 80 civarı


def _uzaklik(renkler, hedef):
    """İki renk arasındaki uzaklığın karesi: küçükse renkler benziyor."""
    return ((renkler - np.asarray(hedef, np.float32)) ** 2).sum(-1)


def _yilan_uzakligi(renkler):
    """Nane ile lavanta arasındaki geçişin en yakın noktasına uzaklık."""
    nane = np.array(NANE, np.float32)
    fark = np.array(LAVANTA, np.float32) - nane
    oran = np.clip(((renkler - nane) @ fark) / (fark @ fark), 0, 1)
    return ((renkler - (nane + oran[..., None] * fark)) ** 2).sum(-1)


def hucre_renkleri(kare):
    """Her hücrenin ortalama kenar rengi ve ortalama orta rengi: iki tane (..., 12, 12, 3)."""
    kare = np.asarray(kare, np.float32)
    bas = kare.shape[:-3]
    parca = kare.reshape(*bas, IZGARA, HUCRE, IZGARA, HUCRE, 3)
    orta = parca[..., :, 1:-1, :, 1:-1, :]
    orta_toplam = orta.sum(axis=(-4, -2))
    orta_adet = (HUCRE - 2) ** 2
    kenar = (parca.sum(axis=(-4, -2)) - orta_toplam) / (HUCRE ** 2 - orta_adet)
    return kenar, orta_toplam / orta_adet


def hucreleri_oku(kare):
    """Kareyi (0-255) hücrelere çevirir: BOS, YEM, BAS, GOVDE. Birçok kare birden de olur."""
    kenar, orta = hucre_renkleri(kare)
    bos = np.minimum(_uzaklik(kenar, KARO_A), _uzaklik(kenar, KARO_B))
    yem = _uzaklik(kenar, ELMA)
    yilan = _yilan_uzakligi(kenar)
    tur = np.stack([bos, yem, yilan], axis=-1).argmin(-1)      # 0 boş, 1 yem, 2 yılan
    goz_var = _uzaklik(orta, GOZ) < _yilan_uzakligi(orta)      # ortası koyuysa baş
    return np.where(tur == 2, np.where(goz_var, BAS, GOVDE), tur)


def kizil_mi(kare):
    """Kare 'oyun bitti' diye kızarmış mı?"""
    kare = np.asarray(kare, np.float32)
    return (kare[..., 0] - kare[..., 1]).mean(axis=(-2, -1)) > KIZIL_ESIK
