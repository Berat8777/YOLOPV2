# YOLOPv2 ile şerit takibi

🇬🇧 [Read in English](README.md)

Kamera görüntüsünden şeritleri bulup aracın şerit ortasında kalması için direksiyon açısı hesaplayan Python betiği. Şubat 2024'te, Türkiye ikincisi olduğumuz **TEKNOFEST Robotaksi 2024** yarışması için yazdım.

## Nasıl çalışıyor?

1. Kare, önceden eğitilmiş YOLOPv2 modeline verilir ve şerit maskesi alınır.
2. Görüntünün alt yarısında sol ve sağ şerit için iki ayrı bölge seçilir.
3. Her bölgede yeterli şerit pikseli varsa ağırlık merkezi bulunur.
4. İki şerit de görünüyorsa hedef nokta ikisinin ortasıdır. Tek şerit görünüyorsa sabit bir yanal kaydırma kullanılır.
5. Hedef noktaya olan açı PID denetleyiciye verilir. Çıktı -1 ile 1 arasında bir direksiyon değerine çevrilir.

## Bana ait olan ve olmayan kısımlar

- **YOLOPv2 modeli ve maske çıkarma fonksiyonları** (`letterbox`, `lane_line_mask`, `driving_area_mask`, `show_seg_result`) [CAIC-AD/YOLOPv2](https://github.com/CAIC-AD/YOLOPv2) projesinden alınıp uyarlandı (MIT lisansı).
- **Bölge seçimi, hedef nokta, açı ve direksiyon hesabı** bana ait.

## Çalıştırma

```bash
pip install torch opencv-python numpy simple-pid
```

1. [Model dosyasını](https://github.com/CAIC-AD/YOLOPv2/releases/download/V0.0.1/yolopv2.pt) indir.
2. `pred.py` içindeki `weights` yolunu değiştir. `source = 0` bilgisayar kamerasını açar, video için dosya yolu yaz.
3. `python pred.py` çalıştır. Çıkmak için `q`.

## Bilinen sorunlar

- PID nesnesi her karede yeniden oluşturuluyor. Bu yüzden integral ve türev terimleri önceki kareleri hatırlamıyor.
- Direksiyon değeri hesaplanıyor ama araca gönderilmiyor.
- Şerit bölgeleri sabit, kamera konumu değişirse yeniden ayarlanmalı.
- Doğruluk ve hız ölçümü henüz yapılmadı.
