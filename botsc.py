import streamlit as st
import google.generativeai as genai
from PIL import Image
import PyPDF2
import docx
import io
import os
from dotenv import load_dotenv

# Configuración de la página
st.set_page_config(
    page_title="Asistente IA - Industria 4.0",
    page_icon="🤖",
    layout="wide"
)

logo=Image.open('logo.png')
st.image(logo)

try:
    API_KEY = st.secrets["GOOGLE_API_KEY"]
except:
    API_KEY = os.getenv("GOOGLE_API_KEY")

if not API_KEY:
    st.error("⚠️ No se encontró la API Key de Google AI Studio.")
    st.info("""
    **Para desarrollo local:** Configura la variable de entorno GOOGLE_API_KEY
    
    **Para Streamlit Cloud:** Agrega tu API Key en los secretos de la app:
    1. Ve a la configuración de tu app en Streamlit Cloud
    2. Sección "Secrets"
    3. Agrega: `GOOGLE_API_KEY = "tu_api_key_aqui"`
    """)
    st.stop()

genai.configure(api_key=API_KEY)

# Inicializar el modelo UNA SOLA VEZ
@st.cache_resource
def get_model():
    return genai.GenerativeModel('gemini-2.0-flash')

model = get_model()

# Inicializar el historial de chat
if "messages" not in st.session_state:
    st.session_state.messages = []
    # Mensaje inicial del sistema
    system_message = """Eres un asistente experto en Inteligencia Artificial e Industria 4.0. 
    Tienes conocimientos profundos en:
    - IoT (Internet de las Cosas)
    - Big Data y Analytics
    - Inteligencia Artificial y Machine Learning
    - Robótica y Automatización
    - Manufactura Inteligente
    - Gemelos Digitales
    - Ciberseguridad Industrial
    - Cloud Computing
    - Sistemas Ciber-Físicos
    
    Proporciona respuestas claras, técnicas y prácticas."""
    st.session_state.messages.append({"role": "system", "content": system_message})

# Función para extraer texto de PDF
def extract_text_from_pdf(pdf_file):
    try:
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        return text
    except Exception as e:
        st.error(f"Error al extraer texto del PDF: {str(e)}")
        return None

# Función para extraer texto de DOCX
def extract_text_from_docx(docx_file):
    try:
        doc = docx.Document(docx_file)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text
    except Exception as e:
        st.error(f"Error al extraer texto del DOCX: {str(e)}")
        return None

# Función para extraer texto de TXT
def extract_text_from_txt(txt_file):
    try:
        return txt_file.read().decode('utf-8')
    except Exception as e:
        st.error(f"Error al extraer texto del TXT: {str(e)}")
        return None

# Título y descripción
st.title("🤖 Asistente IA - Industria 4.0")
st.markdown("### Tu experto en Inteligencia Artificial y Transformación Digital")

# Crear pestañas
tab1, tab2, tab3 = st.tabs(["💬 Chat", "📄 Análisis de Documentos", "🖼️ Análisis de Imágenes"])

# TAB 1: CHAT
with tab1:
    st.markdown("#### Conversa con el asistente sobre IA e Industria 4.0")
    
    # Mostrar historial de chat (excluyendo el mensaje del sistema)
    for message in st.session_state.messages[1:]:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Input del usuario
    if prompt := st.chat_input("Escribe tu pregunta sobre IA o Industria 4.0..."):
        # Agregar mensaje del usuario
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Generar respuesta
        with st.chat_message("assistant"):
            with st.spinner("Pensando..."):
                try:
                    # Crear el contexto completo para el modelo
                    chat_history = "\n".join([f"{msg['role']}: {msg['content']}" for msg in st.session_state.messages])
                    
                    response = model.generate_content(chat_history)
                    st.markdown(response.text)
                    
                    # Guardar respuesta
                    st.session_state.messages.append({"role": "assistant", "content": response.text})
                except Exception as e:
                    st.error(f"Error al generar respuesta: {str(e)}")

# TAB 2: ANÁLISIS DE DOCUMENTOS
with tab2:
    st.markdown("#### Sube un documento para extraer y analizar información")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        uploaded_file = st.file_uploader(
            "Selecciona un archivo (PDF, DOCX, TXT)",
            type=['pdf', 'docx', 'txt'],
            key="doc_uploader"
        )
        
        if uploaded_file:
            st.success(f"✅ Archivo cargado: {uploaded_file.name}")
            
            analyze_button = st.button("🔍 Analizar Documento", key="analyze_doc")
            
            if analyze_button:
                with st.spinner("Extrayendo texto del documento..."):
                    # Extraer texto según el tipo de archivo
                    file_extension = uploaded_file.name.split('.')[-1].lower()
                    
                    text_content = None
                    if file_extension == 'pdf':
                        text_content = extract_text_from_pdf(uploaded_file)
                    elif file_extension == 'docx':
                        text_content = extract_text_from_docx(uploaded_file)
                    elif file_extension == 'txt':
                        text_content = extract_text_from_txt(uploaded_file)
                    
                    if text_content:
                        # Mostrar texto extraído en col2
                        with col2:
                            st.markdown("### 📝 Texto Extraído")
                            with st.expander("Ver texto completo", expanded=False):
                                st.text_area("Contenido:", text_content, height=300, disabled=True)
                        
                        # Analizar con el modelo usando el mismo modelo configurado
                        with st.spinner("🤖 Analizando contenido con IA..."):
                            try:
                                prompt = f"""Analiza el siguiente documento y proporciona:
                                
1. **Resumen Ejecutivo**: Un resumen conciso del contenido principal
2. **Puntos Clave**: Los aspectos más importantes (en bullet points)
3. **Relación con IA e Industria 4.0**: Identifica cualquier mención o aplicación de tecnologías de IA, IoT, automatización, Big Data, etc. Si no hay relación, indica "No se encontró relación directa con IA o Industria 4.0"
4. **Conclusiones**: Principales conclusiones o hallazgos

Documento a analizar:
{text_content[:1500]}
"""
                                
                                response = model.generate_content(prompt)
                                
                                with col2:
                                    st.markdown("### 📊 Análisis del Documento")
                                    st.markdown(response.text)
                                    
                                    # Botón para descargar el análisis
                                    st.download_button(
                                        label="💾 Descargar Análisis",
                                        data=response.text,
                                        file_name=f"analisis_{uploaded_file.name}.txt",
                                        mime="text/plain"
                                    )
                                    
                            except Exception as e:
                                st.error(f"❌ Error al analizar el documento: {str(e)}")
                    else:
                        st.error("❌ No se pudo extraer el texto del documento")

# TAB 3: ANÁLISIS DE IMÁGENES
with tab3:
    st.markdown("#### Sube una imagen para análisis con visión artificial")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        uploaded_image = st.file_uploader(
            "Selecciona una imagen (JPG, PNG, JPEG)",
            type=['jpg', 'png', 'jpeg'],
            key="image_uploader"
        )
        
        if uploaded_image:
            image = Image.open(uploaded_image)
            st.image(image, caption="Imagen cargada", use_container_width=True)
            
            analysis_type = st.radio(
                "Tipo de análisis:",
                ["Análisis general", "Detectar componentes industriales", 
                 "Identificar procesos de manufactura", "Análisis personalizado"]
            )
            
            custom_prompt = None
            if analysis_type == "Análisis personalizado":
                custom_prompt = st.text_area("Describe qué quieres analizar:", 
                                            placeholder="Ejemplo: Identifica todos los sensores y equipos de medición en esta imagen")
            
            analyze_img_button = st.button("🔍 Analizar Imagen", key="analyze_img")
            
            if analyze_img_button:
                with col2:
                    with st.spinner("🤖 Analizando imagen con IA..."):
                        try:
                            # Preparar el prompt según el tipo de análisis
                            prompts = {
                                "Análisis general": """Analiza esta imagen en detalle y proporciona:
                                
1. **Descripción General**: ¿Qué se ve en la imagen?
2. **Elementos Tecnológicos**: Identifica equipos, máquinas, sensores o tecnología visible
3. **Relación con Industria 4.0**: ¿Hay elementos de automatización, IoT, robótica o tecnologías digitales?
4. **Observaciones Técnicas**: Detalles técnicos relevantes

Sé específico y detallado en tu análisis y en español.""",
                                
                                "Detectar componentes industriales": """Analiza esta imagen como un experto en ingeniería industrial y proporciona:

1. **Componentes Identificados**: Lista todos los componentes industriales, maquinaria, sensores, o equipos tecnológicos visibles
2. **Especificaciones Técnicas**: Describe características técnicas observables
3. **Función y Aplicación**: Explica la función probable de cada componente
4. **Estado y Condiciones**: Comenta sobre el estado aparente de los equipos

Sé técnico y preciso y en español.""",
                                
                                "Identificar procesos de manufactura": """Analiza esta imagen como un experto en procesos de manufactura:

1. **Procesos Identificados**: ¿Qué procesos de manufactura se observan?
2. **Líneas de Producción**: Describe el flujo o configuración visible
3. **Nivel de Automatización**: ¿Qué tan automatizado está el proceso?
4. **Tecnologías de Industria 4.0**: Identifica IoT, sensores, sistemas de control, etc.
5. **Mejoras Potenciales**: Sugiere posibles optimizaciones

Proporciona un análisis técnico detallado y en español."""
                            }
                            
                            if analysis_type == "Análisis personalizado" and custom_prompt:
                                analysis_prompt = custom_prompt
                            else:
                                analysis_prompt = prompts.get(analysis_type, prompts["Análisis general"])
                            
                            # Usar el mismo modelo configurado inicialmente
                            response = model.generate_content([analysis_prompt, image])
                            
                            st.markdown("### 🔍 Resultado del Análisis")
                            st.markdown(response.text)
                            
                            # Botón para descargar el análisis
                            st.download_button(
                                label="💾 Descargar Análisis",
                                data=response.text,
                                file_name=f"analisis_imagen_{uploaded_image.name}.txt",
                                mime="text/plain"
                            )
                            
                        except Exception as e:
                            st.error(f"❌ Error al analizar la imagen: {str(e)}")
                            st.info("Asegúrate de que tu API Key tenga acceso a la API de Gemini Vision")

# Sidebar con información
with st.sidebar:
    st.markdown("## ℹ️ Información")
    st.markdown("""
    **Capacidades del asistente:**
    
    - 💬 Chat interactivo sobre IA e Industria 4.0
    - 📄 Análisis de documentos (PDF, DOCX, TXT)
    - 🖼️ Análisis de imágenes con IA
    
    **Temas cubiertos:**
    - IoT y Sensores
    - Machine Learning
    - Automatización
    - Big Data
    - Ciberseguridad
    - Robótica
    - Y más...
    """)
    
    st.markdown("---")
    st.markdown("### 🔑 Configuración")
    st.info("✅ API Key configurada desde variables de entorno")
    st.success(f"🤖 Modelo activo: Gemini 1.5 Pro")
    
    if st.button("🗑️ Limpiar historial de chat"):
        st.session_state.messages = [st.session_state.messages[0]]
        st.rerun()
    
    st.markdown("---")
    st.markdown("**Powered by SAINECO**")
    st.caption("Desarrollado by SAINECO")