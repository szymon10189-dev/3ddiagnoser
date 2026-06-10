import streamlit as st
import requests
from PIL import Image

# Konfiguracja strony
st.set_page_config(
    page_title="AI Diagnosta Wydruków 3D",
    page_icon="🔧",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1E88E5;
        text-align: center;
        margin-bottom: 2rem;
    }
    .diagnosis-card {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
        border-left: 5px solid #1E88E5;
    }
    .problem-badge {
        background-color: #ff4b4b;
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: bold;
        margin: 0.2rem;
        display: inline-block;
    }
    .solution-badge {
        background-color: #00c853;
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: bold;
        margin: 0.2rem;
        display: inline-block;
    }
    .setting-badge {
        background-color: #ff9800;
        color: white;
        padding: 0.3rem 0.8rem;
        border-radius: 15px;
        font-size: 0.9rem;
        margin: 0.1rem;
        display: inline-block;
    }
</style>
""", unsafe_allow_html=True)

def display_results(results):
    """Wyświetla wyniki diagnostyki"""
    
    # Problemy
    st.subheader("📋 Wykryte problemy")
    for problem in results['problems']:
        confidence_percent = problem['confidence'] * 100
        st.markdown(f"""
        <div class="diagnosis-card">
            <span class="problem-badge">{problem['name']}</span>
            <strong>Pewność: {confidence_percent:.1f}%</strong>
            <br>Lokalizacja: {problem.get('location', 'cały wydruk')}
        </div>
        """, unsafe_allow_html=True)
    
    # Rozwiązania
    st.subheader("🛠️ Sugerowane rozwiązania")
    for solution in results['solutions']:
        st.markdown(f"""
        <div class="diagnosis-card">
            <span class="solution-badge">{solution['problem']}</span>
            <ul>
        """, unsafe_allow_html=True)
        
        for action in solution['actions']:
            st.markdown(f"<li>✅ {action}</li>", unsafe_allow_html=True)
        
        # Ustawienia do zmiany
        if solution['settings_to_adjust']:
            st.markdown("<br><strong>Ustawienia do zmiany:</strong>", unsafe_allow_html=True)
            for setting, value in solution['settings_to_adjust'].items():
                st.markdown(f'<span class="setting-badge">{setting}: {value}</span>', unsafe_allow_html=True)
        
        st.markdown("</ul></div>", unsafe_allow_html=True)
    
    # Podobne przypadki
    if results.get('similar_cases'):
        st.subheader("📚 Podobne przypadki")
        for case in results['similar_cases']:
            st.info(f"📖 {case}")
    
    # Ogólna pewność
    overall_confidence = results['confidence_score'] * 100
    st.metric("🎯 Ogólna pewność diagnozy", f"{overall_confidence:.1f}%")

# tutaj podmień opisy dla rezultatów osiągnietych przez openai
recommendations_map = {
    "Cracking": "Wykryto pęknięcia. Zalecana natychmiastowa inspekcja strukturalna i zabezpieczenie szczelin.",
    "Layer_shifting": "Wykryto korozję. Należy oczyścić powierzchnię i nałożyć warstwę antykorozyjną.",
    "Off_platform": "Wykryto pleśń. Konieczne osuszenie pomieszczenia i użycie środków grzybobójczych.",
    "Stringing": "Nie wykryto nieprawidłowości. Stan elementu jest poprawny.",
    "Warping": "Nie wykryto nieprawidłowości. Stan elementu jest poprawny."
}
# Header
st.markdown('<h1 class="main-header">🔧 AI Diagnosta Wydruków 3D</h1>', 
            unsafe_allow_html=True)

# Główna zawartość
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📸 Wrzuć zdjęcie wydruku")
    
    uploaded_file = st.file_uploader(
        "Wybierz zdjęcie",
        type=['jpg', 'jpeg', 'png'],
        help="Zdjęcie powinno pokazywać problem z wydrukiem"
    )
    
    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        st.image(image, caption="Twój wydruk", use_container_width=True)

with col2:
    st.subheader("🔍 Analiza")
    
    if uploaded_file is not None and st.button("🎯 Analizuj wydruk", 
                                              use_container_width=True,
                                              type="primary"):
        
        with st.spinner("AI analizuje problemy..."):
            files = {"file": uploaded_file.getvalue()}
            response = requests.post("http://host.docker.internal:8000/diagnose", files=files)
            print(response.json())
            content = response.json()['choices'][0]['message']['content']
            # hax na literówke w modelu uczącym
            if(content == "Warping"):
                content = "Wraping"
            body_text = recommendations_map.get(content)
            st.markdown(f"#### Diagnoza zakończona pomyślnie - {content}")
            st.info(body_text)

# Footer
st.markdown("---")
st.caption("🖨️ System diagnostyki wydruków 3D | Wersja 1.0")

if __name__ == "__main__":
    pass