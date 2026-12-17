"""Dosya yolları, program okuma/yazma, hata günlüğü ve yedekleme."""
import json
import os
import sys
import zipfile
from datetime import datetime


def base_dir():
    """EXE çalışıyorsa EXE klasörü, kaynak koddan çalışıyorsa proje kökü."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def data_dir():
    path = os.path.join(base_dir(), "data")
    os.makedirs(path, exist_ok=True)
    return path


def sounds_dir():
    path = os.path.join(base_dir(), "assets", "sounds")
    os.makedirs(path, exist_ok=True)
    return path


def schedule_path():
    return os.path.join(data_dir(), "program.json")


def load_schedule():
    path = schedule_path()
    if not os.path.exists(path):
        return {"tatiller": [], "gunler": {}}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_schedule(schedule):
    with open(schedule_path(), "w", encoding="utf-8") as f:
        json.dump(schedule, f, ensure_ascii=False, indent=2)


def log_error(message):
    """Hataları data/hata.log dosyasına yazar. Uygulama çökmez."""
    try:
        path = os.path.join(data_dir(), "hata.log")
        with open(path, "a", encoding="utf-8") as f:
            f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} {message}\n")
    except OSError:
        pass


def backup_to(target_zip):
    """data ve assets klasörlerini tek zip dosyasına yedekler."""
    with zipfile.ZipFile(target_zip, "w", zipfile.ZIP_DEFLATED) as z:
        for folder in ("data", "assets"):
            root = os.path.join(base_dir(), folder)
            for dirpath, _, files in os.walk(root):
                for name in files:
                    full = os.path.join(dirpath, name)
                    z.write(full, os.path.relpath(full, base_dir()))
    return target_zip
