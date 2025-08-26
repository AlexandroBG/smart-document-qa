import os, tempfile, streamlit as st
import time, uuid
import openpyxl
import docx2txt
import pandas as pd
from langchain.prompts import PromptTemplate
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain.chains import create_retrieval_chain
from langchain_community.vectorstores import Chroma
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_community.document_loaders import PyPDFLoader, CSVLoader
from langchain.schema import Document



# Configuración de página
st.set_page_config(
    page_title="RAG Q&A System",
    page_icon="📚",
    layout="wide"
)

st.title("📚 Generative Q&A with LangChain & Gemini")
st.markdown("Upload your documents and ask questions!")

# Información de límites
with st.expander("ℹ️ Rate Limits & Supported Formats"):
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        **Free Tier Limits:**
        - Gemini 2.5 Flash: 15 requests/minute
        - Text Embeddings: 100 requests/minute
        """)
    with col2:
        st.markdown("""
        **Supported Formats:**
        - PDF documents
        - Word documents (.docx, .doc)
        - Excel files (.xlsx)
        - CSV files
        """)

# Sidebar para configuración
with st.sidebar:
    st.header("🔧 Configuration")
    google_api_key = st.text_input("Google API Key", type="password", help="Enter your Google Gemini API key")

    st.header("📁 Document Upload")
    source_docs = st.file_uploader(
        "Upload your documents",
        type=["pdf","docx","doc","csv","xlsx"],
        accept_multiple_files=True,
        help="Select one or more documents to process"
    )

    if source_docs:
        st.success(f"✅ {len(source_docs)} file(s) uploaded")
        for doc in source_docs:
            st.write(f"- {doc.name} ({doc.size} bytes)")

# Main interface
st.header("❓ Ask a Question")
col1, col2 = st.columns([4,1])
query = col1.text_input(
    "Enter your question here",
    placeholder="What would you like to know about your documents?",
    label_visibility="collapsed"
)
submit = col2.button("🔍 Submit", type="primary", use_container_width=True)

# Set API key
if google_api_key:
    os.environ['GOOGLE_API_KEY'] = google_api_key

# Initialize session state
if 'retriever' not in st.session_state:
    st.session_state.retriever = None
if 'loaded_docs' not in st.session_state:
    st.session_state.loaded_docs = None
if 'processing_status' not in st.session_state:
    st.session_state.processing_status = None

# Funciones de carga mejoradas
def load_excel_text(path):
    """Carga contenido de archivos Excel"""
    try:
        wb = openpyxl.load_workbook(path, data_only=True)
        documents = []

        for sheet in wb.worksheets:
            rows = []
            for row in sheet.iter_rows(values_only=True):
                row_data = [str(cell) if cell is not None else "" for cell in row]
                if any(cell.strip() for cell in row_data):  # Solo filas no vacías
                    rows.append(" | ".join(row_data))

            if rows:
                content = "\n".join(rows)
                doc = Document(
                    page_content=content,
                    metadata={
                        "source": os.path.basename(path),
                        "sheet": sheet.title,
                        "type": "excel"
                    }
                )
                documents.append(doc)

        return documents

    except Exception as e:
        st.error(f"Error loading Excel file: {e}")
        return []

def load_word_text(path, filename):
    """Carga contenido de archivos Word con múltiples métodos"""
    try:
        text = ""

        # Método 1: docx2txt (mejor para .docx)
        try:
            text = docx2txt.process(path)
        except:
            pass

        # Método 2: python-docx si docx2txt falla
        if not text or len(text.strip()) < 10:
            try:
                import docx
                doc = docx.Document(path)
                paragraphs = []
                for paragraph in doc.paragraphs:
                    if paragraph.text.strip():
                        paragraphs.append(paragraph.text)
                text = "\n".join(paragraphs)
            except ImportError:
                st.warning("python-docx not installed. Install it for better Word support: pip install python-docx")
            except:
                pass

        # Método 3: Lectura básica para archivos .doc antiguos
        if not text or len(text.strip()) < 10:
            try:
                with open(path, 'rb') as f:
                    raw_content = f.read()

                # Intentar decodificar
                for encoding in ['utf-8', 'latin-1', 'cp1252']:
                    try:
                        text = raw_content.decode(encoding, errors='ignore')
                        # Limpiar caracteres de control
                        text = ''.join(char if ord(char) > 31 or char in '\n\t\r' else ' ' for char in text)
                        break
                    except:
                        continue
            except:
                pass

        if text and text.strip():
            doc = Document(
                page_content=text.strip(),
                metadata={"source": filename, "type": "word"}
            )
            return [doc]
        else:
            st.warning(f"Could not extract text from Word file: {filename}")
            return []

    except Exception as e:
        st.error(f"Error loading Word file {filename}: {e}")
        return []

def load_csv_text(path, filename):
    """Carga contenido de archivos CSV"""
    try:
        # Primero intentar con pandas para mejor manejo
        try:
            df = pd.read_csv(path, encoding='utf-8')
        except UnicodeDecodeError:
            df = pd.read_csv(path, encoding='latin-1')

        # Convertir DataFrame a texto estructurado
        content_lines = []

        # Agregar headers
        headers = " | ".join(df.columns.tolist())
        content_lines.append(f"Headers: {headers}")

        # Agregar filas
        for idx, row in df.iterrows():
            row_text = " | ".join([str(val) for val in row.values])
            content_lines.append(row_text)

        content = "\n".join(content_lines)

        doc = Document(
            page_content=content,
            metadata={"source": filename, "type": "csv", "rows": len(df)}
        )
        return [doc]

    except Exception as e:
        # Fallback a LangChain CSVLoader
        try:
            loader = CSVLoader(file_path=path)
            docs = loader.load()

            valid_docs = []
            for doc in docs:
                if hasattr(doc, 'page_content') and hasattr(doc, 'metadata'):
                    doc.metadata["source"] = filename
                    doc.metadata["type"] = "csv"
                    valid_docs.append(doc)

            return valid_docs

        except Exception as e2:
            st.error(f"Error loading CSV file {filename}: {e2}")
            return []

def load_pdf_text(path, filename):
    """Carga contenido de archivos PDF"""
    try:
        loader = PyPDFLoader(path)
        docs = loader.load_and_split()

        for doc in docs:
            doc.metadata["source"] = filename
            doc.metadata["type"] = "pdf"

        return docs

    except Exception as e:
        st.error(f"Error loading PDF file {filename}: {e}")
        return []

def process_documents(uploaded_files):
    """Procesa todos los documentos subidos"""
    all_documents = []

    progress_bar = st.progress(0)
    status_text = st.empty()

    for i, uploaded_file in enumerate(uploaded_files):
        filename = uploaded_file.name
        ext = filename.split(".")[-1].lower()

        status_text.text(f"Processing {filename}...")
        progress = (i + 1) / len(uploaded_files)
        progress_bar.progress(progress)

        # Crear archivo temporal
        with tempfile.NamedTemporaryFile(delete=False, suffix=f".{ext}") as tmp_file:
            tmp_file.write(uploaded_file.read())
            tmp_file_path = tmp_file.name

        try:
            documents = []

            if ext == "pdf":
                documents = load_pdf_text(tmp_file_path, filename)
            elif ext in ["docx", "doc"]:
                documents = load_word_text(tmp_file_path, filename)
            elif ext == "xlsx":
                documents = load_excel_text(tmp_file_path)
            elif ext == "csv":
                documents = load_csv_text(tmp_file_path, filename)
            else:
                st.warning(f"Unsupported file type: {ext}")
                continue

            all_documents.extend(documents)

        except Exception as e:
            st.error(f"Error processing {filename}: {e}")
        finally:
            # Limpiar archivo temporal
            try:
                os.remove(tmp_file_path)
            except:
                pass

    progress_bar.empty()
    status_text.empty()

    return all_documents

# Lógica principal
if submit:
    if not google_api_key:
        st.error("⚠️ Please provide your Google API key in the sidebar.")
    elif not query:
        st.error("⚠️ Please enter a question.")
    elif not source_docs:
        st.error("⚠️ Please upload at least one document.")
    else:
        # Verificar si necesitamos reprocesar documentos
        need_reprocess = (
            st.session_state.loaded_docs is None or
            st.session_state.loaded_docs != source_docs or
            st.session_state.retriever is None
        )

        if need_reprocess:
            with st.spinner("🔄 Processing documents..."):
                try:
                    # Procesar documentos
                    all_documents = process_documents(source_docs)

                    if not all_documents:
                        st.error("❌ No valid content could be extracted from the uploaded documents.")
                    else:
                        # Filtrar documentos válidos
                        valid_documents = [
                            doc for doc in all_documents
                            if hasattr(doc, 'page_content') and
                               hasattr(doc, 'metadata') and
                               doc.page_content.strip()
                        ]

                        if not valid_documents:
                            st.error("❌ No valid text content found in documents.")
                        else:
                            # Crear embeddings
                            embeddings = GoogleGenerativeAIEmbeddings(
                                model="models/text-embedding-004",
                                task_type="retrieval_document"
                            )

                            # Pausa para evitar rate limits
                            time.sleep(1)

                            # Crear vectorstore
                            persist_directory = f"./chroma_db_{str(uuid.uuid4())[:8]}"
                            vectorstore = Chroma.from_documents(
                                documents=valid_documents,
                                embedding=embeddings,
                                persist_directory=persist_directory,
                                collection_name="documents"
                            )

                            st.session_state.retriever = vectorstore.as_retriever(
                                search_kwargs={"k": 5}
                            )
                            st.session_state.loaded_docs = source_docs

                            st.success(f"✅ Successfully processed {len(source_docs)} files with {len(valid_documents)} text chunks!")

                except Exception as e:
                    st.error(f"❌ Error processing documents: {e}")
                    st.session_state.retriever = None

        # Generar respuesta
        if st.session_state.retriever:
            try:
                with st.spinner("🤖 Generating response..."):
                    # Configurar LLM
                    llm = ChatGoogleGenerativeAI(
                        model="gemini-2.5-flash",
                        temperature=0.1,
                        max_tokens=1500,
                        max_retries=3
                    )

                    # Template de prompt
                    template = """
                    You are a helpful AI assistant that answers questions based on the provided context.
                    If the context doesn't contain enough information to answer the question, please say so clearly.
                    Provide detailed and accurate answers based on the available information.

                    Context: {context}

                    Question: {input}

                    Answer:
                    """

                    prompt = PromptTemplate.from_template(template)

                    # Crear cadenas
                    combine_docs_chain = create_stuff_documents_chain(llm, prompt)
                    chain = create_retrieval_chain(st.session_state.retriever, combine_docs_chain)

                    # Generar respuesta
                    response = chain.invoke({"input": query})

                    # Mostrar respuesta
                    st.header("🤖 Answer")
                    st.write(response['answer'])

                    # Mostrar fuentes
                    if 'context' in response and response['context']:
                        with st.expander("📋 Sources Used"):
                            for i, doc in enumerate(response['context']):
                                source = doc.metadata.get('source', 'Unknown')
                                doc_type = doc.metadata.get('type', 'unknown')
                                st.markdown(f"**Source {i+1}:** {source} ({doc_type})")

                                preview = doc.page_content[:300] + "..." if len(doc.page_content) > 300 else doc.page_content
                                st.text(preview)
                                st.divider()

            except Exception as e:
                st.error(f"❌ Error generating response: {e}")
        else:
            st.error("❌ Document processing failed. Please try again.")

# Información adicional en sidebar
if st.session_state.retriever:
    with st.sidebar:
        st.header("📊 Status")
        st.success("✅ Documents processed and ready!")
        if st.button("🗑️ Clear Documents"):
            st.session_state.retriever = None
            st.session_state.loaded_docs = None
            st.rerun()
