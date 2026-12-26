# YOLOPv2 ile şerit takibi

🇬🇧 [Read in English](README.md)

[![CI](https://github.com/Berat8777/YOLOPV2/actions/workflows/ci.yml/badge.svg)](https://github.com/Berat8777/YOLOPV2/actions/workflows/ci.yml)

Kamera görüntüsünden şeritleri bulup aracın şerit ortasında kalması için direksiyon açısı hesaplayan Python betiği. Şubat 2024'te, Türkiye ikincisi olduğumuz **TEKNOFEST Robotaksi 2024** yarışması için yazdım.

## Nasıl çalışıyor?

1. Kare, önceden eğitilmiş YOLOPv2 modeline verilir ve şerit maskesi alınır.
2. Görüntünün alt yarısında sol ve sağ şerit için iki ayrı bölge seçilir.
3. Her bölgede yeterli şerit pikseli varsa ağırlık merkezi bulunur.
4. İki şerit de görünüyorsa hedef nokta ikisinin ortasıdır. Tek şerit görünüyorsa sabit bir yanal kaydırma kullanılır.
5. Hedef noktaya olan açı PID denetleyiciye verilir. Çıktı -1 ile 1 arasında bir direksiyon değerine çevrilir.

## Bana ait olan ve olmayan kısımlar

- **YOLOPv2 modeli ve maske çıkarma fonksiyonları** (`pred.py` içindeki `letterbox`, `lane_line_mask`, `show_seg_result`) [CAIC-AD/YOLOPv2](https://github.com/CAIC-AD/YOLOPv2) projesinden alınıp uyarlandı (MIT lisansı).
- **Bölge seçimi, hedef nokta, açı ve direksiyon hesabı** (`lane.py`) bana ait.

## Çalıştırma

[Model dosyasını](https://github.com/CAIC-AD/YOLOPv2/releases/download/V0.0.1/yolopv2.pt) bu klasöre indir, sonra:

```bash
pip install -r requirements.txt

python pred.py                     # bilgisayarın kamerası
python pred.py --source yol.mp4    # video
python pred.py --source yol.mp4 --output sonuc.mp4 --no-window
```

Çıkmak için `q`. Bütün seçenekler için `python pred.py --help`. Şerit görünmüyorsa direksiyon değeri üretilmez.

## Bilinen sorunlar

- PID denetleyicinin varsayılan olarak yalnızca oransal terimi açık (`--pid 1.8 0 0`). İntegral ve türev katsayıları araçta veya simülasyonda ayarlanmalı.
- Direksiyon değeri hesaplanıyor ama araca gönderilmiyor.
- Şerit bölgeleri sabit, kamera konumu değişirse yeniden ayarlanmalı.
- Doğruluk ve hız ölçümü henüz yapılmadı.
