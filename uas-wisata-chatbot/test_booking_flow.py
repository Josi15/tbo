import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from fsm import TourismChatbotFSM

bot = TourismChatbotFSM()

def ask(msg):
    r, s = bot.get_response(msg)
    print(f"\nUSER: {msg}")
    print(f"STATE: {s}")
    print(f"BOT: {r}")
    print("-" * 50)

print("=" * 50)
print("TEST 1: Complete Booking Flow + Post-Booking Menu")
print("=" * 50)

# Start booking
ask('booking')
# Choose destination
ask('Bali')
# Choose type
ask('hotel')
# Choose count
ask('2 orang')
# Choose nights
ask('1 malam')
# Confirm
ask('konfirmasi')
# After confirm, try to navigate from post_booking menu
# Try booking lagi
ask('booking lagi')
# Choose destination
ask('Yogyakarta')
# Choose type
ask('tour')
# Choose count
ask('3 orang')
# Confirm second booking
ask('konfirmasi')
# View bookings
ask('lihat booking')
# Back to menu
ask('selesai')

print("\n" + "=" * 50)
print("TEST 2: Check destination info formatting")
print("=" * 50)

bot2 = TourismChatbotFSM()
msg = "info tentang Bali"
r, s = bot2.get_response(msg)
print(f"\n👤 USER: {msg}")
print(f"🎮 STATE: {s}")
print(f"🤖 BOT: {r}")

print("\n✅ Test complete!")
