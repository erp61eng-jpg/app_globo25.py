import os
import random
import subprocess
import time
from datetime import datetime
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Globo da Sorte 25 - Mega-Sena",
    page_icon="🎱",
    layout="centered"
)

PASTA_EXPORTACAO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "exportacoes")
PRIMOS = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59}

st.markdown("""
<style>
    .bola-container {
        display: grid;
        grid-template-columns: repeat(5, 1fr);
        gap: 10px;
        max-width: 420px;
        margin: 15px auto;
        padding: 15px;
        background: #111827;
        border-radius: 16px;
        border: 2px solid #10b981;
        box-shadow: 0 4px 15px rgba(16, 185, 129, 0.2);
    }
    .bola {
        aspect-ratio: 1;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 800;
        font-size: 1.25rem;
        color: #ffffff;
        background: radial-gradient(circle at 30% 30%, #34d399, #059669, #064e3b);
        box-shadow: 2px 4px 8px rgba(0,0,0,0.5);
        animation: popIn 0.35s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    }
    .bola-vazia {
        aspect-ratio: 1;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 600;
        font-size: 1rem;
        color: #4b5563;
        background: #1f2937;
        border: 1px dashed #374151;
    }
    @keyframes popIn {
        0% { transform: scale(0.2); opacity: 0; }
        100% { transform: scale(1); opacity: 1; }
    }
    .stButton>button {
        width: 100%;
        border-radius: 12px;
        font-weight: bold;
        font-size: 1.1rem;
        padding: 0.6rem 1rem;
    }
</style>
""", unsafe_allow_html=True)

if "sorteadas" not in st.session_state:
    st.session_state.sorteadas = []


def salvar_e_abrir_notepad(dezenas, fmt_espaco, fmt_virgula, fmt_hifen, pares, impares, primos, soma):
    os.makedirs(PASTA_EXPORTACAO, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    caminho_txt = os.path.join(PASTA_EXPORTACAO, f"cercado_25_{timestamp}.txt")

    conteudo = (
        f"GLOBO DA SORTE - 25 DEZENAS MEGA-SENA\n"
        f"Data/Hora: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n"
        f"========================================\n"
        f"Espaco:  {fmt_espaco}\n"
        f"Virgula: {fmt_virgula}\n"
        f"Hifen:   {fmt_hifen}\n"
        f"Linha a linha:\n" + "\n".join(f"{d:02d}" for d in dezenas) + "\n"
        f"========================================\n"
        f"Pares/Impares: {pares}P / {impares}I | Primos: {primos} | Soma: {soma}\n"
    )

    with open(caminho_txt, "w", encoding="utf-8") as f:
        f.write(conteudo)

    if os.name == "nt":
        subprocess.Popen(["notepad.exe", caminho_txt])

    return caminho_txt


def validar_conjunto_25(dezenas, filtrar_paridade=True, filtrar_linhas=True, max_seq=3):
    dezenas_ord = sorted(dezenas)

    if filtrar_paridade:
        pares = sum(1 for d in dezenas_ord if d % 2 == 0)
        if not (10 <= pares <= 15):
            return False

    if filtrar_linhas:
        linhas = set((d - 1) // 10 for d in dezenas_ord)
        if len(linhas) < 5:
            return False

    seq_atual = 1
    for i in range(1, len(dezenas_ord)):
        if dezenas_ord[i] == dezenas_ord[i - 1] + 1:
            seq_atual += 1
            if seq_atual > max_seq:
                return False
        else:
            seq_atual = 1

    return True


def gerar_pool_25(filtrar_paridade, filtrar_linhas, max_seq):
    for _ in range(5000):
        candidatas = random.sample(range(1, 61), 25)
        if validar_conjunto_25(candidatas, filtrar_paridade, filtrar_linhas, max_seq):
            return candidatas
    return random.sample(range(1, 61), 25)


def renderizar_globo_html(girando=False, ultima_bola=None, som_ativo=True):
    bola_txt = f"{ultima_bola:02d}" if ultima_bola else "?"
    html_code = f"""
    <div style="display:flex; flex-direction:column; align-items:center; justify-content:center; font-family:sans-serif;">
        <canvas id="globoCanvas" width="220" height="220"></canvas>
    </div>
    <script>
        const canvas = document.getElementById('globoCanvas');
        const ctx = canvas.getContext('2d');
        const girando = {str(girando).lower()};
        const ultimaBola = "{bola_txt}";
        const somAtivo = {str(som_ativo).lower()};

        function tocarSomBola() {{
            if (!somAtivo) return;
            try {{
                const AudioCtx = window.AudioContext || window.webkitAudioContext;
                const audioCtx = new AudioCtx();
                const osc = audioCtx.createOscillator();
                const gain = audioCtx.createGain();
                osc.type = 'triangle';
                osc.frequency.setValueAtTime(520, audioCtx.currentTime);
                osc.frequency.exponentialRampToValueAtTime(880, audioCtx.currentTime + 0.12);
                gain.gain.setValueAtTime(0.15, audioCtx.currentTime);
                gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + 0.15);
                osc.connect(gain);
                gain.connect(audioCtx.destination);
                osc.start();
                osc.stop(audioCtx.currentTime + 0.15);
            }} catch(e) {{}}
        }}

        if (girando && ultimaBola !== "?") {{
            tocarSomBola();
        }}

        const cores = ['#10b981', '#3b82f6', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899'];
        let bolinhas = [];
        for (let i = 0; i < 35; i++) {{
            bolinhas.push({{
                x: 110 + (Math.random() - 0.5) * 110,
                y: 110 + (Math.random() - 0.5) * 110,
                vx: (Math.random() - 0.5) * (girando ? 14 : 1.5),
                vy: (Math.random() - 0.5) * (girando ? 14 : 1.5),
                r: 8,
                cor: cores[i % cores.length]
            }});
        }}

        function desenhar() {{
            ctx.clearRect(0, 0, 220, 220);

            ctx.fillStyle = '#374151';
            ctx.fillRect(65, 202, 90, 12);
            ctx.fillStyle = '#1f2937';
            ctx.fillRect(85, 190, 50, 12);

            ctx.beginPath();
            ctx.arc(110, 102, 90, 0, Math.PI * 2);
            ctx.fillStyle = 'rgba(17, 24, 39, 0.85)';
            ctx.fill();
            ctx.lineWidth = 4;
            ctx.strokeStyle = girando ? '#10b981' : '#4b5563';
            ctx.stroke();

            bolinhas.forEach(b => {{
                b.x += b.vx;
                b.y += b.vy;
                const dx = b.x - 110;
                const dy = b.y - 102;
                const dist = Math.sqrt(dx*dx + dy*dy);
                if (dist > 78) {{
                    const angle = Math.atan2(dy, dx);
                    b.x = 110 + Math.cos(angle) * 78;
                    b.y = 102 + Math.sin(angle) * 78;
                    b.vx = -b.vx * 0.95 + (Math.random() - 0.5) * (girando ? 4 : 0.2);
                    b.vy = -b.vy * 0.95 + (Math.random() - 0.5) * (girando ? 4 : 0.2);
                }}
                ctx.beginPath();
                ctx.arc(b.x, b.y, b.r, 0, Math.PI * 2);
                ctx.fillStyle = b.cor;
                ctx.fill();
            }});

            ctx.beginPath();
            ctx.arc(110, 102, 34, 0, Math.PI * 2);
            ctx.fillStyle = ultimaBola !== "?" ? '#059669' : '#1f2937';
            ctx.fill();
            ctx.lineWidth = 3;
            ctx.strokeStyle = '#ffffff';
            ctx.stroke();

            ctx.fillStyle = '#ffffff';
            ctx.font = 'bold 26px sans-serif';
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            ctx.fillText(ultimaBola, 110, 104);

            requestAnimationFrame(desenhar);
        }}
        desenhar();
    </script>
    """
    components.html(html_code, height=230)


st.title("🎱 Globo da Sorte — 25 Dezenas")
st.caption("Sorteio bola a bola com exportação para o Notepad e seu sistema de fechamento.")

with st.sidebar:
    st.header("⚙️ Ritmo e Filtros")
    velocidade = st.slider(
        "Intervalo entre bolas (segundos)",
        min_value=0.15,
        max_value=1.50,
        value=0.45,
        step=0.05
    )
    som_ativo = st.checkbox("🔊 Efeitos Sonoros", value=True)
    st.divider()
    st.subheader("Filtros Estatísticos (25 Bolas)")
    f_paridade = st.checkbox("Equilibrar Pares/Ímpares (10 a 15)", value=True)
    f_linhas = st.checkbox("Cobrir mín. 5 das 6 linhas", value=True)
    max_seq = st.selectbox("Máximo de números seguidos", [2, 3, 4, 5], index=1)

col1, col2 = st.columns([2, 1])
with col1:
    btn_iniciar = st.button("🎰 GIRAR GLOBO (25 DEZENAS)", type="primary")
with col2:
    btn_limpar = st.button("🗑️ Limpar")

if btn_limpar:
    st.session_state.sorteadas = []
    st.rerun()

globo_placeholder = st.empty()
status_placeholder = st.empty()
grade_placeholder = st.empty()


def desenhar_grade_25(lista_atual):
    bolas_html = '<div class="bola-container">'
    for i in range(25):
        if i < len(lista_atual):
            bolas_html += f'<div class="bola">{lista_atual[i]:02d}</div>'
        else:
            bolas_html += f'<div class="bola-vazia">{i+1}º</div>'
    bolas_html += '</div>'
    grade_placeholder.markdown(bolas_html, unsafe_allow_html=True)


if btn_iniciar:
    st.session_state.sorteadas = []
    sequencia_sorteio = gerar_pool_25(f_paridade, f_linhas, max_seq)
    atuais = []
    for idx, bola in enumerate(sequencia_sorteio, start=1):
        atuais.append(bola)
        with globo_placeholder:
            renderizar_globo_html(girando=True, ultima_bola=bola, som_ativo=som_ativo)
        status_placeholder.info(f"🎲 Sorteando bola **{idx} de 25**... Saiu a dezena **{bola:02d}**!")
        desenhar_grade_25(atuais)
        time.sleep(velocidade)

    st.session_state.sorteadas = sorted(atuais)
    with globo_placeholder:
        renderizar_globo_html(girando=False, ultima_bola=None, som_ativo=False)
    status_placeholder.success("✅ **25 Dezenas Sorteadas e Ordenadas!**")
    desenhar_grade_25(st.session_state.sorteadas)
else:
    with globo_placeholder:
        renderizar_globo_html(girando=False, ultima_bola=None, som_ativo=False)
    if st.session_state.sorteadas:
        status_placeholder.success("✅ **25 Dezenas prontas** para exportar.")
    else:
        status_placeholder.caption("Clique em **GIRAR GLOBO** para iniciar o sorteio bola a bola.")
    desenhar_grade_25(st.session_state.sorteadas)

if len(st.session_state.sorteadas) == 25:
    dezenas = st.session_state.sorteadas
    pares = sum(1 for d in dezenas if d % 2 == 0)
    impares = 25 - pares
    primos = sum(1 for d in dezenas if d in PRIMOS)
    soma = sum(dezenas)

    st.divider()
    st.subheader("📊 Raio-X do Cercado (25 Dezenas)")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Pares / Ímpares", f"{pares}P / {impares}I")
    m2.metric("Primos", f"{primos}")
    m3.metric("Soma Total", f"{soma}")
    m4.metric("Linhas Cobertas", f"{len(set((d-1)//10 for d in dezenas))}/6")

    fmt_espaco = " ".join(f"{d:02d}" for d in dezenas)
    fmt_virgula = ", ".join(f"{d:02d}" for d in dezenas)
    fmt_hifen = " - ".join(f"{d:02d}" for d in dezenas)

    tab1, tab2, tab3 = st.tabs(["Espaço", "Vírgula", "Hífen"])
    with tab1:
        st.code(fmt_espaco, language="text")
    with tab2:
        st.code(fmt_virgula, language="text")
    with tab3:
        st.code(fmt_hifen, language="text")

    if st.button("📝 Gravar e Abrir no Notepad"):
        caminho_gerado = salvar_e_abrir_notepad(
            dezenas, fmt_espaco, fmt_virgula, fmt_hifen, pares, impares, primos, soma
        )
        st.success(f"Arquivo aberto no Notepad: `{caminho_gerado}`")
