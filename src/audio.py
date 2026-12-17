"""Ses çalma. Sesler sırayla, kesintisiz çalınır."""
import os
import threading

import pygame

from storage import log_error, sounds_dir

_lock = threading.Lock()
_ready = False


def _init():
    global _ready
    if not _ready:
        try:
            pygame.mixer.init()
            _ready = True
        except pygame.error as e:
            log_error(f"Ses sürücüsü başlatılamadı: {e}")
            return False
    return True


def play_sequence(files, volume=1.0):
    """Verilen ses dosyalarını sırayla çalar. Bir ses bitmeden diğeri başlamaz."""
    with _lock:
        if not _init():
            return
        for name in files:
            path = os.path.join(sounds_dir(), name)
            if not os.path.exists(path):
                log_error(f"Ses dosyası bulunamadı: {name}")
                continue
            try:
                sound = pygame.mixer.Sound(path)
                sound.set_volume(volume)
                channel = sound.play()
                while channel and channel.get_busy():
                    pygame.time.wait(100)
            except pygame.error as e:
                log_error(f"Ses çalınamadı ({name}): {e}")


def play_async(files, volume=1.0):
    threading.Thread(target=play_sequence, args=(files, volume), daemon=True).start()
