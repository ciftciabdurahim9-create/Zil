"""Akıllı Okul Zil Sistemi - ana pencere ve sistem tepsisi."""
import os
import sys
import traceback
from datetime import datetime

from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtWidgets import (
    QApplication, QGridLayout, QHBoxLayout, QHeaderView, QLabel, QMainWindow,
    QMenu, QMessageBox, QPushButton, QStyle, QSystemTrayIcon, QTableWidget,
    QTableWidgetItem, QVBoxLayout, QWidget,
)

import scheduler
from storage import backup_to, base_dir, log_error

AYLAR = ["OCAK", "ŞUBAT", "MART", "NİSAN", "MAYIS", "HAZİRAN",
         "TEMMUZ", "AĞUSTOS", "EYLÜL", "EKİM", "KASIM", "ARALIK"]
GUNLER = ["PAZARTESİ", "SALI", "ÇARŞAMBA", "PERŞEMBE", "CUMA", "CUMARTESİ", "PAZAR"]

HIZLI_ISLEMLER = [
    ("Zil çal", ["ders_zili.wav"]),
    ("Anons", ["anons_koridor.mp3"]),
    ("İstiklal Marşı", ["istiklal_marsi.mp3"]),
    ("Siren", ["siren.wav"]),
    ("Saygı Duruşu", ["anons_saygi_durusu.mp3"]),
]

STIL = """
QWidget { background: #f4f6fa; font-size: 11pt; }
QLabel#baslik { font-size: 18pt; font-weight: bold; color: #1d3557; }
QLabel#rozet { background: #2a9d8f; color: white; border-radius: 10px; padding: 4px 12px; }
QLabel#saat { font-size: 40pt; font-weight: bold; color: #1d3557; }
QLabel#kart { background: white; border-radius: 8px; padding: 12px; }
QPushButton { background: #1d3557; color: white; border-radius: 6px; padding: 10px; }
QPushButton:hover { background: #457b9d; }
"""


class MainWindow(QMainWindow):
    def __init__(self, start_hidden=False):
        super().__init__()
        self.setWindowTitle("AKILLI OKUL ZİL SİSTEMİ")
        self.resize(720, 640)
        self.setStyleSheet(STIL)
        self._tablo_gunu = None

        merkez = QWidget()
        self.setCentralWidget(merkez)
        ana = QVBoxLayout(merkez)

        # Üst durum
        ust = QHBoxLayout()
        baslik = QLabel("AKILLI OKUL ZİL SİSTEMİ")
        baslik.setObjectName("baslik")
        self.rozet = QLabel("Sistem aktif")
        self.rozet.setObjectName("rozet")
        ust.addWidget(baslik)
        ust.addStretch()
        ust.addWidget(self.rozet)
        ana.addLayout(ust)

        # Canlı saat ve tarih
        self.saat = QLabel("--:--:--")
        self.saat.setObjectName("saat")
        self.saat.setAlignment(Qt.AlignCenter)
        self.tarih = QLabel("")
        self.tarih.setAlignment(Qt.AlignCenter)
        ana.addWidget(self.saat)
        ana.addWidget(self.tarih)

        # Sıradaki zil ve kalan süre
        kartlar = QHBoxLayout()
        self.sonraki = QLabel("")
        self.sonraki.setObjectName("kart")
        self.sonraki.setAlignment(Qt.AlignCenter)
        self.kalan = QLabel("")
        self.kalan.setObjectName("kart")
        self.kalan.setAlignment(Qt.AlignCenter)
        kartlar.addWidget(self.sonraki)
        kartlar.addWidget(self.kalan)
        ana.addLayout(kartlar)

        # Bugünün ders programı
        ana.addWidget(QLabel("Bugünün Ders Programı"))
        self.tablo = QTableWidget(0, 2)
        self.tablo.setHorizontalHeaderLabels(["Saat", "Çalınacak sesler"])
        self.tablo.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.tablo.setEditTriggers(QTableWidget.NoEditTriggers)
        ana.addWidget(self.tablo)

        # Hızlı işlemler
        izgara = QGridLayout()
        for i, (ad, sesler) in enumerate(HIZLI_ISLEMLER):
            btn = QPushButton(ad)
            btn.clicked.connect(lambda _=False, s=sesler: scheduler.play_manual(s))
            izgara.addWidget(btn, i // 3, i % 3)
        ana.addLayout(izgara)

        # Alt işlemler
        alt = QHBoxLayout()
        self.btn_duraklat = QPushButton("Sistemi Duraklat")
        self.btn_duraklat.clicked.connect(self.toggle_pause)
        btn_yedek = QPushButton("Yedekle")
        btn_yedek.clicked.connect(self.yedekle)
        btn_klasor = QPushButton("Program Klasörü")
        btn_klasor.clicked.connect(self.klasor_ac)
        for b in (self.btn_duraklat, btn_yedek, btn_klasor):
            alt.addWidget(b)
        ana.addLayout(alt)

        # Sayaç: her saniye
        self.zamanlayici = QTimer(self)
        self.zamanlayici.timeout.connect(self.guncelle)
        self.zamanlayici.start(1000)

        self.tepsi_olustur()
        self.guncelle()
        if start_hidden:
            self.hide()
        else:
            self.show()

    # ---- Sistem tepsisi ----
    def tepsi_olustur(self):
        ikon = self.style().standardIcon(QStyle.SP_ComputerIcon)
        self.setWindowIcon(ikon)
        self.tepsi = QSystemTrayIcon(ikon, self)
        menu = QMenu()
        menu.addAction("Pencereyi Aç", self.pencereyi_goster)
        self.tepsi_duraklat = menu.addAction("Duraklat", self.toggle_pause)
        menu.addSeparator()
        menu.addAction("Çıkış", self.uygulamadan_cik)
        self.tepsi.setContextMenu(menu)
        self.tepsi.setToolTip("Akıllı Okul Zil Sistemi")
        self.tepsi.activated.connect(self.tepsi_tiklandi)
        self.tepsi.show()

    def tepsi_tiklandi(self, reason):
        if reason in (QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick):
            self.pencereyi_goster()

    def pencereyi_goster(self):
        self.show()
        self.raise_()
        self.activateWindow()

    def closeEvent(self, event):
        # Pencere kapatılınca uygulama tepsiye iner, kapanmaz
        event.ignore()
        self.hide()

    def uygulamadan_cik(self):
        self.tepsi.hide()
        QApplication.quit()

    # ---- İşlemler ----
    def toggle_pause(self):
        yeni = not scheduler.is_paused()
        scheduler.set_paused(yeni)
        self.btn_duraklat.setText("Sistemi Devam Ettir" if yeni else "Sistemi Duraklat")
        self.tepsi_duraklat.setText("Devam Et" if yeni else "Duraklat")
        self.guncelle()

    def yedekle(self):
        varsayilan = os.path.join(os.path.expanduser("~"), f"okul-zil-yedek-{datetime.now():%Y%m%d-%H%M}.zip")
        try:
            backup_to(varsayilan)
            QMessageBox.information(self, "Yedek", f"Yedek oluşturuldu:\n{varsayilan}")
        except OSError as e:
            log_error(f"Yedekleme hatası: {e}")
            QMessageBox.warning(self, "Yedek", "Yedek oluşturulamadı.")

    def klasor_ac(self):
        yol = os.path.join(base_dir(), "data")
        if hasattr(os, "startfile"):
            os.startfile(yol)

    # ---- Her saniye güncelleme ----
    def guncelle(self):
        try:
            scheduler.tick()
        except Exception:
            log_error(traceback.format_exc())

        now = datetime.now()
        self.saat.setText(now.strftime("%H:%M:%S"))
        self.tarih.setText(f"{GUNLER[now.weekday()]} • {now.day} {AYLAR[now.month - 1]} {now.year}")

        if scheduler.is_paused():
            self.rozet.setText("Sistem durduruldu")
        elif scheduler.is_holiday(now):
            self.rozet.setText("Tatil - zil kapalı")
        else:
            self.rozet.setText("Sistem aktif")

        try:
            ev, zaman = scheduler.next_event(now)
        except Exception:
            log_error(traceback.format_exc())
            ev, zaman = None, None

        if ev:
            self.sonraki.setText(f"Sıradaki zil\n{ev['saat']}\n{', '.join(ev['sesler'][:1])}")
            kalan = int((zaman - now).total_seconds())
            self.kalan.setText(f"Geri sayım\n{kalan // 3600:02d}:{(kalan % 3600) // 60:02d}:{kalan % 60:02d}")
        else:
            self.sonraki.setText("Sıradaki zil\nYok")
            self.kalan.setText("Geri sayım\n--:--:--")

        if self._tablo_gunu != now.date():
            self._tablo_doldur(now)
            self._tablo_gunu = now.date()

        self.tepsi_duraklat.setText("Devam Et" if scheduler.is_paused() else "Duraklat")

    def _tablo_doldur(self, now):
        olaylar = scheduler.todays_events(now)
        self.tablo.setRowCount(len(olaylar))
        for row, ev in enumerate(olaylar):
            self.tablo.setItem(row, 0, QTableWidgetItem(ev["saat"]))
            self.tablo.setItem(row, 1, QTableWidgetItem(", ".join(ev["sesler"])))


def hata_yakala(tip, deger, izleme):
    log_error("".join(traceback.format_exception(tip, deger, izleme)))


def main():
    sys.excepthook = hata_yakala
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    baslat_gizli = "--tepsi" in sys.argv
    pencere = MainWindow(start_hidden=baslat_gizli)
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
                             
