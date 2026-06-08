from engine import TourismEngine
from data import tourism_data, booking_prices
import random
import json
import os
from datetime import datetime

BOOKINGS_FILE = os.path.join(os.path.dirname(__file__), "bookings.json")

class TourismChatbotFSM:
    def __init__(self):
        self.engine = TourismEngine()
        self.state = "start"
        self.context = {
            "destinasi": None,
            "booking_data": {},     # transient booking in-progress
            "booking_step": None,   # step name for wizard
            "last_recommendation": None
        }

        self.states = {
            "start": self.handle_start,
            "greeting": self.handle_greeting,
            "destination_info": self.handle_destination_info,
            "recommendation": self.handle_recommendation,
            "booking": self.handle_booking,
            "post_booking": self.handle_post_booking,
            "weather": self.handle_weather,
            "goodbye": self.handle_goodbye
        }

    # --- persistence helpers ---
    def _load_bookings(self):
        if not os.path.exists(BOOKINGS_FILE):
            return []
        try:
            with open(BOOKINGS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []

    def _save_booking(self, record):
        bookings = self._load_bookings()
        bookings.append(record)
        with open(BOOKINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(bookings, f, ensure_ascii=False, indent=2)

    # --- state transition ---
    def transition(self, intent):
        if self.state == 'post_booking':
            if intent in ['destination', 'recommendation', 'booking', 'weather', 'view_booking']:
                if intent == 'booking':
                    return 'booking'
                if intent == 'goodbye':
                    return 'goodbye'
                return 'post_booking'
            if intent == 'goodbye':
                return 'goodbye'
            return 'post_booking'
        
        # Keep view_booking routed to booking handler (when not in post_booking)
        if intent == 'view_booking':
            return 'booking'

        # When in booking flow, treat goodbye-like words as booking content
        if self.state == 'booking' and intent == 'goodbye':
            return 'booking'

        transitions = {
            "start": {
                "greeting": "greeting",
                "destination": "destination_info",
                "recommendation": "recommendation",
                "weather": "weather",
                "booking": "booking",
                "goodbye": "goodbye"
            },
            "greeting": {
                "greeting": "greeting",
                "destination": "destination_info",
                "recommendation": "recommendation",
                "weather": "weather",
                "booking": "booking",
                "goodbye": "goodbye"
            },
            "destination_info": {
                "destination": "destination_info",
                "recommendation": "recommendation",
                "weather": "weather",
                "booking": "booking",
                "goodbye": "goodbye"
            },
            "recommendation": {
                "destination": "destination_info",
                "recommendation": "recommendation",
                "weather": "weather",
                "booking": "booking",
                "goodbye": "goodbye"
            },
            "weather": {
                "destination": "destination_info",
                "recommendation": "recommendation",
                "weather": "weather",
                "booking": "booking",
                "goodbye": "goodbye"
            },
            "booking": {
                "booking": "booking",
                "view_booking": "booking",
                "goodbye": "booking"
            },
            "post_booking": {
                "destination": "destination_info",
                "recommendation": "recommendation",
                "booking": "booking",
                "weather": "weather",
                "goodbye": "goodbye"
            },
            "goodbye": {
                "greeting": "greeting"
            }
        }
        return transitions.get(self.state, {}).get(intent, self.state)

    # --- handlers ---
    def handle_start(self, intent, message):
        return (
            "🌏 **Selamat datang di Wisata Nusantara!**\n\n"
            "Saya adalah asisten perjalanan AI berbasis **Finite State Machine**. Saya bisa membantu:\n\n"
            "📍 Info destinasi wisata\n"
            "🏨 Rekomendasi hotel & tour\n"
            "☀️ Cek cuaca terkini\n"
            "📅 Booking perjalanan\n\n"
            "**Mulai dengan bilang 'halo' atau tanya tentang destinasi favoritmu!** ✨"
        )

    def handle_greeting(self, intent, message):
        greetings = [
            "Halo traveler! 👋 Mau kemana liburan kali ini?",
            "Selamat datang kembali! 🎒 Ada destinasi yang ingin kamu eksplorasi?",
            "Hai! Siap menjelajahi keindahan Nusantara? 🇮🇩",
            "Namaste! 🌄 Ada yang bisa saya bantu untuk perjalananmu?"
        ]
        return random.choice(greetings)

    def handle_destination_info(self, intent, message):
        destination = self.engine.parse_destination(message)
        if not destination:
            return "📍 **Destinasi apa yang ingin kamu ketahui?**\n\nContoh: Bali, Yogyakarta, Raja Ampat, Lombok"
        self.context["destinasi"] = destination
        if destination in tourism_data:
            data = tourism_data[destination]
            response = (
                f"✨ **{destination.upper()}** ✨\n\n"
                f"📝 **Deskripsi:** {data['description']}\n\n"
                f"🏖️ **Tempat Wisata Populer:**\n{self._format_list(data['attractions'])}\n\n"
                f"🍽️ **Kuliner Khas:**\n{self._format_list(data['culinary'])}\n\n"
                f"🎭 **Budaya & Tradisi:** {data['culture']}\n\n"
                f"💰 **Estimasi Biaya:** {data['estimated_cost']}\n\n"
                f"📅 **Waktu Terbaik Berkunjung:** {data['best_time']}"
            )
            return response
        return f"Maaf, saya belum punya informasi lengkap tentang **{destination}**. Coba destinasi lain ya! 🏝️"

    def handle_recommendation(self, intent, message):
        txt = message.lower()
        if "murah" in txt or "budget" in txt:
            recommendations = ["Yogyakarta", "Bandung", "Malang", "Solo"]
            reason = "cocok untuk liburan hemat 🎒"
        elif "pantai" in txt or "beach" in txt:
            recommendations = ["Bali", "Lombok", "Raja Ampat", "Labuan Bajo"]
            reason = "punya pantai terindah 🏖️"
        elif "gunung" in txt or "mountain" in txt:
            recommendations = ["Bandung", "Malang", "Bromo", "Dieng"]
            reason = "menawarkan pemandangan gunung yang memukau ⛰️"
        elif "budaya" in txt or "culture" in txt:
            recommendations = ["Yogyakarta", "Solo", "Ubud", "Toraja"]
            reason = "kaya akan budaya dan tradisi 🎭"
        else:
            recommendations = ["Bali", "Yogyakarta", "Lombok", "Raja Ampat"]
            reason = "menjadi favorit wisatawan ✨"
        rec_list = "\n".join([f"• {r}" for r in recommendations[:4]])
        return (
            "🎯 **Rekomendasi Wisata untukmu!**\n\n"
            f"Berdasarkan preferensimu, berikut destinasi yang {reason}:\n\n"
            f"{rec_list}\n\n"
            "**Ketik nama destinasinya untuk info lebih detail!** 🚀"
        )

    def handle_booking(self, intent, message):
        lm = message.lower().strip()

        # View saved bookings
        if "lihat" in lm and ("booking" in lm or "pesanan" in lm or "reservasi" in lm):
            bookings = self._load_bookings()
            if not bookings:
                return "Belum ada booking tersimpan."
            lines = []
            for b in bookings:
                lines.append(f"ID {b['id']} | {b['type'].title()} | {b.get('destination','-')} | {b['qty']} orang | Total: Rp{b['total']:,}")
            return "📋 Daftar Booking:\n" + "\n".join(lines)

        # Cancel active flow
        if "batal" in lm or "cancel" in lm:
            if self.context.get('booking_step'):
                self.context['booking_step'] = None
                self.context['booking_data'] = {}
                self.state = 'start'
                return "🗑️ Alur booking dibatalkan. Kamu bisa memulai lagi kapan saja."
            return "Tidak ada proses booking aktif."

        # Confirm (including 'selesai')
        if any(k in lm for k in ["konfirmasi", "confirm", "bayar", "selesai"]):
            bd = self.context.get('booking_data') or {}
            if bd and bd.get('total'):
                booking_id = random.randint(10000, 99999)
                record = {
                    'id': booking_id,
                    'type': bd.get('type'),
                    'destination': bd.get('destination'),
                    'qty': bd.get('qty'),
                    'nights': bd.get('nights', 0),
                    'unit_price': bd.get('unit_price'),
                    'total': bd.get('total'),
                    'timestamp': datetime.utcnow().isoformat()
                }
                self._save_booking(record)
                # clear booking flow and move to post_booking menu
                self.context['booking_step'] = None
                self.context['booking_data'] = {}
                self.context['last_booking_id'] = booking_id
                self.state = 'post_booking'
                nights_text = f"Malam: {record['nights']}\n" if record.get('nights') else ""
                return (
                    f"✅ Booking berhasil! ID: {booking_id}\n\n"
                    f"Tipe: {record['type'].title()}\n"
                    f"Jumlah: {record['qty']} orang\n"
                    f"{nights_text}"
                    f"Total dibayar: Rp{record['total']:,}\n\n"
                    "Apa lagi yang ingin kamu lakukan?\n\n"
                    "• Booking lagi\n"
                    "• Lihat wisata lain\n"
                    "• Lihat booking saya\n"
                    "• Selesai"
                )
            return "Tidak ada pesanan yang siap dikonfirmasi."

        # Start booking wizard
        step = self.context.get('booking_step')
        bd = self.context.get('booking_data', {})

        if not step and intent == 'booking':
            self.context['booking_step'] = 'select_destination'
            dests = list(tourism_data.keys())
            opts = "\n".join([f"{i+1}. {d}" for i,d in enumerate(dests)])
            return (
                "🎫 Dimana kamu ingin booking? Pilih destinasi dengan nomor atau ketik nama:\n\n"
                f"{opts}\n\n"
                "Contoh: '1' atau 'Bali'"
            )

        # select_destination
        if step == 'select_destination':
            dests = list(tourism_data.keys())
            chosen = None
            if lm.isdigit():
                idx = int(lm)-1
                if 0 <= idx < len(dests):
                    chosen = dests[idx]
            else:
                for d in dests:
                    if d.lower() in lm:
                        chosen = d
                        break
            if not chosen:
                return "Pilihan tidak dikenali. Ketik nomor atau nama destinasi yang valid."
            bd['destination'] = chosen
            self.context['booking_data'] = bd
            self.context['booking_step'] = 'select_type'
            return (
                f"Destinasi: {chosen}\nPilih tipe booking:\n1. hotel\n2. transport\n3. tour\n4. ticket\n\n"
                "Ketik nama tipe atau nomor pilihan."
            )

        # select_type
        if step == 'select_type':
            chosen = None
            mapping = {'1':'hotel','2':'transport','3':'tour','4':'ticket'}
            if lm in mapping:
                chosen = mapping[lm]
            else:
                for t in ['hotel','transport','tour','ticket']:
                    if t in lm:
                        chosen = t
                        break
            if not chosen:
                return "Tipe tidak dikenali. Pilih hotel/transport/tour/ticket (atau nomor)."
            bd['type'] = chosen
            self.context['booking_data'] = bd
            self.context['booking_step'] = 'select_count'
            return "Berapa orang? (contoh: '2 orang')"

        # select_count
        if step == 'select_count':
            import re
            mm = re.search(r"(\d+)", lm)
            if not mm:
                return "Jumlah tidak terdeteksi. Ketik angka jumlah orang, mis. '3' atau '3 orang'."
            qty = int(mm.group(1))
            bd['qty'] = qty
            self.context['booking_data'] = bd
            if bd.get('type') == 'hotel':
                self.context['booking_step'] = 'select_nights'
                return "Berapa malam? (contoh: '2 malam')"
            unit = booking_prices.get(bd['type'])
            total = unit * qty
            bd.update({'unit_price': unit, 'total': total})
            self.context['booking_data'] = bd
            self.context['booking_step'] = 'confirm'
            return (f"Ringkasan: {bd['type'].title()} di {bd.get('destination','-')} | {qty} orang\n"
                    f"Harga per orang: Rp{unit:,} | Total: Rp{total:,}\n\n"
                    "Ketik 'konfirmasi' untuk menyelesaikan atau 'batal' untuk membatalkan.")

        # select_nights
        if step == 'select_nights':
            import re
            mn = re.search(r"(\d+)", lm)
            if not mn:
                return "Jumlah malam tidak terdeteksi. Ketik angka mis. '3 malam'."
            nights = int(mn.group(1))
            bd['nights'] = nights
            unit = booking_prices.get('hotel')
            total = unit * bd.get('qty', 1) * nights
            bd.update({'unit_price': unit, 'total': total})
            self.context['booking_data'] = bd
            self.context['booking_step'] = 'confirm'
            return (f"Ringkasan: Hotel di {bd.get('destination','-')} | {bd.get('qty', 1)} orang x {nights} malam\n"
                    f"Harga per orang/per malam: Rp{unit:,} | Total: Rp{total:,}\n\n"
                    "Ketik 'konfirmasi' untuk menyelesaikan atau 'batal' untuk membatalkan.")

        # If nothing matched
        return "Untuk booking, ketik 'booking' untuk memulai alur booking interaktif atau 'lihat booking' untuk melihat pesananmu."

    def handle_post_booking(self, intent, message):
        """Handle menu choices after successful booking."""
        lm = message.lower().strip()
        
        # Lihat booking saya (view bookings) - CHECK FIRST before "booking" pattern
        if any(k in lm for k in ["lihat booking", "pesanan saya", "booking saya", "pesanan", "3"]):
            bookings = self._load_bookings()
            if not bookings:
                return "Belum ada booking tersimpan."
            lines = []
            for b in bookings:
                lines.append(f"ID {b['id']} | {b['type'].title()} | {b.get('destination','-')} | {b['qty']} orang | Total: Rp{b['total']:,}")
            return "📋 Daftar Booking:\n" + "\n".join(lines)
        
        # Booking lagi - only match "booking lagi", not just "booking"
        if any(k in lm for k in ["booking lagi", "booking ulang", "pesan lagi", "1"]):
            self.state = 'booking'
            self.context['booking_step'] = 'select_destination'
            dests = list(tourism_data.keys())
            opts = "\n".join([f"{i+1}. {d}" for i,d in enumerate(dests)])
            return (
                "🎫 Dimana kamu ingin booking? Pilih destinasi dengan nomor atau ketik nama:\n\n"
                f"{opts}\n\n"
                "Contoh: '1' atau 'Bali'"
            )
        
        # Lihat wisata lain (browse destinations) - stay in post_booking state
        if any(k in lm for k in ["lihat wisata", "wisata lain", "2"]):
            return "📍 **Destinasi apa yang ingin kamu ketahui?**\n\nContoh: Bali, Yogyakarta, Raja Ampat, Lombok"
        
        # If user types destination name while in post_booking, show info but stay in post_booking
        destination = self.engine.parse_destination(message)
        if destination and destination in tourism_data:
            data = tourism_data[destination]
            return (
                f"✨ **{destination.upper()}** ✨\n\n"
                f"📝 **Deskripsi:** {data['description']}\n\n"
                f"🏖️ **Tempat Wisata Populer:**\n{self._format_list(data['attractions'])}\n\n"
                f"🍽️ **Kuliner Khas:**\n{self._format_list(data['culinary'])}\n\n"
                f"🎭 **Budaya & Tradisi:** {data['culture']}\n\n"
                f"💰 **Estimasi Biaya:** {data['estimated_cost']}\n\n"
                f"📅 **Waktu Terbaik Berkunjung:** {data['best_time']}"
            )
        
        # Selesai / Goodbye
        if any(k in lm for k in ["selesai", "goodbye", "bye", "sampai jumpa", "4"]):
            self.state = 'goodbye'
            goodbyes = [
                "Terima kasih! 🌏 Semoga perjalananmu menyenangkan! ✨",
                "Sampai jumpa! Jangan lupa explore Indonesia! 🇮🇩",
                "Happy traveling! 🎒 Kapan pun butuh bantuan, saya siap!"
            ]
            return random.choice(goodbyes)
        
        # Default fallback untuk post_booking menu
        return (
            "Apa lagi yang ingin kamu lakukan?\n\n"
            "• Booking lagi\n"
            "• Lihat wisata lain\n"
            "• Lihat booking saya\n"
            "• Selesai"
        )
    
    def _map_intent_to_state(self, intent):
        """Helper to map intent to state."""
        mapping = {
            'destination': 'destination_info',
            'recommendation': 'recommendation',
            'booking': 'booking',
            'weather': 'weather',
            'goodbye': 'goodbye'
        }
        return mapping.get(intent, self.state)

    def handle_weather(self, intent, message):
        destination = self.engine.parse_destination(message)
        weather_data = {
            "Bali": "☀️ Cerah (28-32°C) | Cocok untuk pantai! 🏖️",
            "Yogyakarta": "🌤️ Sedang berawan (26-30°C) | Nyaman untuk jalan-jalan",
            "Jakarta": "⛅ Berawan (27-33°C) | Potensi hujan sore",
            "Bandung": "🌧️ Hujan ringan (18-24°C) | Suhu dingin, bawa jaket!",
            "Lombok": "☀️ Cerah (28-31°C) | Perfect untuk snorkeling!",
            "Raja Ampat": "🌤️ Cerah berawan (26-30°C) | Air laut tenang"
        }
        if destination and destination in weather_data:
            return f"🌤️ **Prakiraan Cuaca di {destination}**\n\n{weather_data[destination]}"
        return "📍 **Cek Cuaca Destinasi**\n\nKetik nama kota, contoh: 'Cuaca di Bali'"

    def handle_goodbye(self, intent, message):
        goodbyes = [
            "Terima kasih! 🌏 Semoga perjalananmu menyenangkan! ✨",
            "Sampai jumpa! Jangan lupa explore Indonesia! 🇮🇩",
            "Happy traveling! 🎒 Kapan pun butuh bantuan, saya siap!"
        ]
        return random.choice(goodbyes)

    def _format_list(self, items):
        if isinstance(items, list):
            return "\n".join([f"• {item}" for item in items[:5]])
        return f"• {items}"

    def get_response(self, message):
        intent = self.engine.detect_intent(message)
        new_state = self.transition(intent)
        print(f"[DEBUG] Intent: {intent}, Current State: {self.state}, New State: {new_state}")
        self.state = new_state
        response = self.states[self.state](intent, message)
        print(f"[DEBUG] After handler, State: {self.state}")
        return response, self.state
