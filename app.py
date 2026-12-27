import streamlit as st

from rag import CampusGPT

st.set_page_config(page_title="CampusGPT", page_icon="🎓")
st.title("🎓 CampusGPT")
st.caption("On-device university knowledge assistant. Your document and questions stay on this computer.")


@st.cache_resource(show_spinner="Reading and indexing the PDF...")
def load(pdf_bytes):
    return CampusGPT(pdf_bytes)


upload = st.file_uploader("Upload a university PDF (40+ pages)", type="pdf")
if not upload:
    st.stop()

bot = load(upload.getvalue())
st.success(f"Indexed {len(bot.pages)} pages into {len(bot.chunks)} passages.")
if len(bot.pages) < 40:
    st.warning("The assignment asks for a document of at least 40 pages.")

question = st.chat_input("Ask about the document")
if question:
    st.chat_message("user").write(question)
    with st.spinner("Thinking locally..."):
        try:
            result = bot.ask(question)
        except Exception as error:
            st.error(f"Could not reach the local model. Is Ollama running? Details: {error}")
            st.stop()
    with st.chat_message("assistant"):
        st.write(result["answer"])
        if result["cited"]:
            st.markdown("**Source page(s):** " + ", ".join(map(str, result["cited"])))
        st.caption(f"{result['seconds']:.1f} s")
    st.subheader("Passages the assistant was given")
    for hit in result["passages"]:
        with st.expander(f"Page {hit['page']} (PDF page {hit['pdf_page']}), similarity {hit['score']:.2f}"):
            st.text(hit["text"])
