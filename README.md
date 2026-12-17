# Akıllı Okul Zil Sistemi

Windows 7/8/10/11 için, internet olmadan çalışan, sistem tepsisinde duran otomatik okul zili programı.

## Özellikler
- Haftanın her günü için ayrı ders programı (Cuma, Cumartesi, Pazar dahil)
- Ders, teneffüs ve çıkış zilleri, Türkçe sesli anonslar
- İstiklal Marşı, siren ve saygı duruşu akışı
- Tatil günlerinde zil kapatma
- Pencere kapatıldığında sistem tepsisinde çalışmaya devam eder
- Hatalar `data/hata.log` dosyasına yazılır, program çökmez

## Program düzenleme
Zil saatleri `data/program.json` dosyasında tutulur.
- `gunler` altında her gün için `olaylar` listesi vardır.
- Her olay: `"saat": "HH:MM"` ve `"sesler"` (sırayla çalınacak ses dosyaları).
- `tatiller` listesine `"2026-12-25"` gibi tarihler yazarak o günlerde zili kapatabilirsiniz.

Ses dosyaları `assets/sounds` klasöründedir. Kendi dosyanızı (ör. `istiklal_marsi.mp3`) bu klasöre koyup program.json'da adını kullanabilirsiniz.

## GitHub'dan EXE ve Setup.exe alma
1. Projeyi bir GitHub reposuna yükleyin.
2. `main` veya `master` dalına gönderdiğinizde Actions otomatik çalışır.
3. Actions sekmesindeki çalıştırmanın **Artifacts** bölümünden `AkilliOkulZil-Windows` indirilir. İçinde `Setup.exe` ve `dist` klasörü bulunur.
4. `v1.0.0` gibi bir etiket atarsanız dosya **Releases** bölümüne de eklenir.

## Önemli notlar
- **İstiklal Marşı:** Ses dosyası otomatik üretilmez. `assets/sounds/istiklal_marsi.mp3` olarak kendi kaydınızı ekleyin; yoksa o adım sessiz geçer.
- **Windows 7:** Kod Python 3.8 ve PyQt5 5.15 ile hazırlanmıştır, ancak Windows 7 üzerinde Qt 5.15 resmi olarak desteklenmez. Gerçek makinelerde test etmeniz gerekir.
- **Kod imzalama:** İmzasız EXE/Setup dosyaları Windows SmartScreen uyarısı verebilir. Dağıtım için sertifika ile imzalama önerilir.
- **Anonslar:** Anonslar derleme sırasında Google metin-seslendirme (gTTS) ile üretilir. Son kullanıcıda internet gerekmez.
- **Yerel geliştirme:** Kaynak koddan çalıştırmak için önce `pip install -r requirements.txt` ve `python scripts/make_sounds.py` komutlarını çalıştırın, sonra `python src/main.py`.
- **Yedekleme:** Uygulamadaki "Yedekle" butonu program ve ses dosyalarını bir zip dosyasına kaydeder.
- **Kaldırma:** Kaldırma işlemi uygulama klasörünü (data dahil) siler. Önce yedek alın.
