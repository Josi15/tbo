import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from fsm import TourismChatbotFSM
from engine import TourismEngine

engine = TourismEngine()

# Test intent detection
msg = "lihat booking"
intent = engine.detect_intent(msg)
print(f"Message: '{msg}'")
print(f"Intent: {intent}")
print()

# Test post_booking menu handling
bot = TourismChatbotFSM()
bot.state = 'post_booking'
bot.context['booking_data'] = {'total': 100000}  
bot.context['booking_step'] = None

print(f"Initial state: {bot.state}")
r, s = bot.get_response("lihat booking")
print(f"After 'lihat booking':")
print(f"State: {s}")
print(f"Response: {r[:80]}...")
