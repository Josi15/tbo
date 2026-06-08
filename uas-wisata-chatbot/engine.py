import re

class TourismEngine:
    def __init__(self):
        self.intent_patterns = {
            "greeting": r"\b(halo|hai|selamat pagi|selamat siang|hello|hi|hey|pagi)\b",
            "destination": r"\b(info|tentang|detail|ceritakan|jelaskan)\s*(.*?)(bali|yogyakarta|jogja|jakarta|bandung|lombok|raja ampat|komodo|bromo|dieng|malang)\b",
            "recommendation": r"\b(rekomendasi|sarankan|saran|cari|mau liburan|mau wisata|liburan ke|wisata ke)\b",
            "weather": r"\b(cuaca|weather|hujan|panas|suhu|info cuaca|cek cuaca)\b",
            "booking": r"\b(booking|pesan|reservasi|beli tiket|sewa hotel|paket tour)\b",
            "goodbye": r"\b(terima kasih|makasih|thanks|bye|dadah|selamat tinggal|sampai jumpa|goodbye)\b",
            # view bookings
            "view_booking": r"\b(lihat|tampilkan|show).*(booking|pesanan|reservasi|pesanan saya|pesananku)\b"
        }
        
        self.destinations = [
            "bali", "yogyakarta", "jogja", "jakarta", "bandung", 
            "surabaya", "lombok", "raja ampat", "rajaampat", 
            "komodo", "labuan bajo", "bromo", "dieng", "malang"
        ]
    
    def detect_intent(self, text):
        text_lower = text.lower()
        
        if re.search(self.intent_patterns["goodbye"], text_lower):
            return "goodbye"
        
        if re.search(self.intent_patterns["view_booking"], text_lower):
            return "view_booking"
        
        for intent, pattern in self.intent_patterns.items():
            if intent == "view_booking":
                continue 
            if re.search(pattern, text_lower):
                return intent
        
        for dest in self.destinations:
            if dest in text_lower:
                return "destination"
        
        return "greeting"
    
    def parse_destination(self, text):
        text_lower = text.lower()
        
        for dest in self.destinations:
            if dest in text_lower:
                if dest == "jogja":
                    return "Yogyakarta"
                elif dest == "rajaampat":
                    return "Raja Ampat"
                return dest.title()
        
        return None

    def parse_booking(self, text):
        text_lower = text.lower()
        booking_type = None
        if any(k in text_lower for k in ["hotel", "penginapan", "kamar"]):
            booking_type = "hotel"
        elif any(k in text_lower for k in ["transport", "mobil", "travel", "antar"]):
            booking_type = "transport"
        elif any(k in text_lower for k in ["tour", "paket tour", "paket"]):
            booking_type = "tour"
        elif any(k in text_lower for k in ["tiket", "tiket masuk", "tiket wisata"]):
            booking_type = "ticket"


        count = None
        m = re.search(r"(\d+)\s*(orang|people|pax)", text_lower)
        if m:
            count = int(m.group(1))
        else:
            m2 = re.search(r"untuk\s*(\d+)", text_lower)
            if m2:
                count = int(m2.group(1))
            else:
                m3 = re.search(r"(\d+)", text_lower)
                if m3:
                    count = int(m3.group(1))


        nights = 1
        mn = re.search(r"(\d+)\s*(malam|night)", text_lower)
        if mn:
            nights = int(mn.group(1))

        destination = self.parse_destination(text)

        return {
            "type": booking_type,
            "count": count,
            "destination": destination,
            "nights": nights
        }