import streamlit as st
from fsm import TourismChatbotFSM
from data import tourism_data
import random

# Konfigurasi halaman
st.set_page_config(
    page_title="Wisata Nusantara - AI Travel Assistant",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&display=swap');
    
    * {
        font-family: 'Space Grotesk', sans-serif;
    }
    
    .stApp {
        background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
    }
    
    .stChatMessage {
        background: rgba(255, 255, 255, 0.08);
        backdrop-filter: blur(10px);
        border-radius: 20px;
        border: 1px solid rgba(255, 255, 255, 0.15);
        padding: 15px;
        margin: 10px 0;
    }
    
    .main-title {
        text-align: center;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-size: 3rem;
        font-weight: 800;
        margin-bottom: 0;
    }
    
    .subtitle {
        text-align: center;
        color: #a0aec0;
        font-size: 1rem;
        margin-top: -10px;
        margin-bottom: 20px;
    }
    
    .info-card {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
        border-radius: 15px;
        padding: 12px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        text-align: center;
    }
    
    [data-testid="stSidebar"] {
        background: rgba(0, 0, 0, 0.5);
        backdrop-filter: blur(20px);
        border-right: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    .stButton button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border: none;
        border-radius: 25px;
        padding: 8px 20px;
        font-weight: 600;
        color: white;
    }
    
    .stButton button:hover {
        transform: scale(1.02);
    }
    
    .stChatInput input {
        background: rgba(255, 255, 255, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 30px;
        color: white;
    }
    
    .status-badge {
        background: linear-gradient(135deg, #00f2fe, #4facfe);
        border-radius: 20px;
        padding: 5px 12px;
        display: inline-block;
        font-size: 0.75rem;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# Inisialisasi session state
if "chatbot" not in st.session_state:
    st.session_state.chatbot = TourismChatbotFSM()
if "messages" not in st.session_state:
    st.session_state.messages = []

# Header
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.markdown('<h1 class="main-title">✨ Wisata Nusantara ✨</h1>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">Your AI Travel Companion | Powered by Finite State Automata</p>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("### 🧭 **Travel Dashboard**")
    st.markdown("---")
    
    current_state = st.session_state.chatbot.state
    state_emoji = {"start": "🔵", "greeting": "🟢", "destination_info": "🟣", 
                   "recommendation": "🟠", "booking": "🟡", "weather": "🔷", "goodbye": "🔴"}
    st.markdown(f"""
    <div class="status-badge">
        {state_emoji.get(current_state, '⚪')} CURRENT STATE: <strong>{current_state.upper()}</strong>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown("#### 🏆 **Top Destinations**")
    for dest, info in list(tourism_data.items())[:4]:
        st.markdown(f"📍 **{dest}**  \n<small>{info['short_desc']}</small>", unsafe_allow_html=True)
        st.markdown("---")
    
    if st.button("🔄 **Reset Conversation**", use_container_width=True):
        st.session_state.chatbot = TourismChatbotFSM()
        st.session_state.messages = []
        st.rerun()
    
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; font-size: 0.7rem; color: #666;">
        🎓 <b>Projek Mata Kuliah Teori Bahasa & Otomata</b><br>
        Implementasi FSM untuk Chatbot Pariwisata
    </div>
    """, unsafe_allow_html=True)

# Info cards
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown('<div class="info-card">🏝️ <b>5.000+</b><br><small>Destinasi</small></div>', unsafe_allow_html=True)
with col2:
    st.markdown('<div class="info-card">🏨 <b>10.000+</b><br><small>Akomodasi</small></div>', unsafe_allow_html=True)
with col3:
    st.markdown('<div class="info-card">☀️ <b>28°C</b><br><small>Cuaca</small></div>', unsafe_allow_html=True)
with col4:
    st.markdown('<div class="info-card">💰 <b>Rp18.152</b><br><small>USD Rate</small></div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Chat
st.markdown("### 💬 **Travel Assistant Chat**")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Tanya tentang destinasi wisata, rekomendasi liburan, cuaca, atau booking..."):
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    with st.spinner("🤔 Memproses..."):
        response, new_state = st.session_state.chatbot.get_response(prompt)
    
    with st.chat_message("assistant"):
        st.markdown(response)
        st.caption(f"🎮 FSM State: `{new_state}`")
    
    st.session_state.messages.append({"role": "assistant", "content": response})
    st.rerun()

# Suggestions
st.markdown("---")
st.markdown("#### 💡 **Try asking me:**")
suggestions = [
    "🏝️ Rekomendasi liburan di Bali",
    "🗿 Tempat wisata di Yogyakarta",
    "☀️ Info cuaca di Lombok",
    "📅 Saya mau booking tour"
]
cols = st.columns(2)
for i, s in enumerate(suggestions):
    with cols[i % 2]:
        if st.button(s, use_container_width=True):
            with st.chat_message("user"):
                st.markdown(s)
            st.session_state.messages.append({"role": "user", "content": s})
            response, ns = st.session_state.chatbot.get_response(s)
            with st.chat_message("assistant"):
                st.markdown(response)
            st.session_state.messages.append({"role": "assistant", "content": response})
            st.rerun()