"""Zil sesleri (WAV) ve Türkçe anonsları (MP3) üretir.

Anonslar için internet gerekir (gTTS). Bu betik yalnızca derleme sırasında
çalışır; son kullanıcının bilgisayarında internet gerekmez.
İstiklal Marşı kayıt telif hakkı nedeniyle otomatik üretilmez: kendi dosyanızı
assets/sounds/istiklal_marsi.mp3 olarak koymanız gerekir.
"""
import math
import os
import struct
import sys
import wave

# Windows CI konsolu (cp1252) Türkçe karakterleri yazdıramaz; çıktıyı UTF-8'e zorla
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except AttributeError:
    pass

RATE = 22050
AMP = 0.6 * 32767
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets", "sounds")

ANONSLAR = {
    "anons_ogretmen_ders_basla.mp3": "Ders başlamıştır. Değerli öğretmenlerimize ve öğrencilerimize iyi dersler dileriz.",
    "anons_teneffus_bitti.mp3": "Teneffüs sona ermiştir. Lütfen sınıflarınıza geçiniz. İyi dersler.",
    "anons_ders_bitti.mp3": "Ders sona ermiştir. Tüm öğrencilerimize iyi teneffüsler dileriz.",
    "anons_koridor.mp3": "Değerli öğrencilerimiz, koridorlarda koşmayınız. Arkadaşlarınızı rahatsız etmeyiniz. Okul kurallarına uyalım.",
    "anons_temizlik.mp3": "Değerli öğrencilerimiz, lütfen yerlere çöp atmayınız. Sınıfınızı ve ortak kullanım alanlarını temiz tutunuz. Temiz bir okul, hepimizin sorumluluğudur.",
    "anons_okul_cikis.mp3": "Değerli öğrencilerimiz, okul çıkış zili çalmıştır. Çıkışlarda acele etmeyiniz, koridorlarda koşmayınız ve merdivenleri dikkatli kullanınız. Hepinize iyi günler dileriz.",
    "anons_istiklal_oncesi.mp3": "Değerli öğretmenlerimiz ve öğrencilerimiz, İstiklal Marşı için lütfen hazır olalım.",
    "anons_saygi_durusu.mp3": "Cumhuriyetimizin kurucusu Gazi Mustafa Kemal Atatürk ve tüm şehitlerimiz anısına sizleri saygı duruşuna davet ediyoruz.",
}


def _write_wav(name, samples):
    path = os.path.join(OUT, name)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1.0, min(1.0, s)) * AMP)) for s in samples))


def _silence(seconds):
    return [0.0] * int(RATE * seconds)


def _bell(freq, seconds):
    """Zil benzeri: iki harmonik, üstel sönümleme."""
    n = int(RATE * seconds)
    out = []
    for i in range(n):
        t = i / RATE
        env = math.exp(-3.0 * t / seconds)
        out.append(env * (0.7 * math.sin(2 * math.pi * freq * t) + 0.3 * math.sin(2 * math.pi * 2 * freq * t)))
    return out


def make_bell_sounds():
    # Ders başlangıç zili: üç vuruş
    samples = []
    for _ in range(3):
        samples += _bell(1000, 0.9) + _silence(0.25)
    _write_wav("ders_zili.wav", samples)

    # Ders bitiş zili: iki uzun vuruş, daha düşük ton
    samples = _bell(660, 1.6) + _silence(0.3) + _bell(660, 1.6)
    _write_wav("ders_bitis_zili.wav", samples)


def make_siren():
    """600 Hz ile 1400 Hz arasında gidip gelen siren, 6 saniye."""
    seconds = 6.0
    n = int(RATE * seconds)
    samples, phase = [], 0.0
    for i in range(n):
        t = i / RATE
        freq = 1000 + 400 * math.sin(2 * math.pi * t / 3.0)
        phase += 2 * math.pi * freq / RATE
        samples.append(0.8 * math.sin(phase))
    _write_wav("siren.wav", samples)


def make_announcements():
    try:
        from gtts import gTTS
    except ImportError:
        print("gTTS kurulu değil, anonslar atlandı.")
        return
    for name, text in ANONSLAR.items():
        path = os.path.join(OUT, name)
        if os.path.exists(path):
            continue
        gTTS(text=text, lang="tr").save(path)
        print("Üretildi:", name)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    make_bell_sounds()
    make_siren()
    make_announcements()
    print("Ses dosyaları hazır:", os.path.abspath(OUT))
    
