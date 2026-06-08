import random
from datetime import datetime

def get_greeting_by_time():
    hour = datetime.now().hour
    if hour < 12:
        return "Selamat pagi"
    elif hour < 18:
        return "Selamat siang"
    else:
        return "Selamat malam"

def get_random_tip():
    tips = [
        "💡 Selalu bawa power bank!",
        "💡 Booking hotel lebih awal!",
        "💡 Cek cuaca sebelum berangkat!",
    ]
    return random.choice(tips)