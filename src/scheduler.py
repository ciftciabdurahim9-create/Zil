"""Zil zamanlayıcı. Her saniye çağrılır, zamanı gelen zili bir kez çalar."""
from datetime import datetime

import audio
from storage import load_schedule

GUN_ANAHTARLARI = ["pazartesi", "sali", "carsamba", "persembe", "cuma", "cumartesi", "pazar"]

_fired = set()
_paused = False


def set_paused(value):
    global _paused
    _paused = value


def is_paused():
    return _paused


def is_holiday(now):
    return now.strftime("%Y-%m-%d") in load_schedule().get("tatiller", [])


def todays_events(now=None):
    now = now or datetime.now()
    schedule = load_schedule()
    day = schedule.get("gunler", {}).get(GUN_ANAHTARLARI[now.weekday()], {})
    return sorted(day.get("olaylar", []), key=lambda e: e["saat"])


def next_event(now):
    """Bugün için bir sonraki zil ve zamanı; yoksa (None, None)."""
    current = now.strftime("%H:%M")
    for ev in todays_events(now):
        if ev["saat"] > current:
            when = datetime.strptime(now.strftime("%Y-%m-%d ") + ev["saat"], "%Y-%m-%d %H:%M")
            return ev, when
    return None, None


def tick():
    """Zil zamanı geldiyse çalar. Aynı olay aynı gün iki kez çalmaz."""
    global _fired
    if _paused:
        return
    now = datetime.now()
    if is_holiday(now):
        return
    day_key = now.strftime("%Y-%m-%d")
    minute = now.strftime("%H:%M")
    # Gün değiştiyse eski kayıtları temizle
    _fired = {k for k in _fired if k.startswith(day_key)}
    for index, ev in enumerate(todays_events(now)):
        if ev["saat"] != minute:
            continue
        key = f"{day_key} {minute} {index}"
        if key in _fired:
            continue
        _fired.add(key)
        audio.play_async(ev["sesler"])


def play_manual(files):
    """Manuel zil ve anons: zamanlamadan bağımsız, her zaman çalışır."""
    audio.play_async(files)
