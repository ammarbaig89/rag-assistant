import requests
import streamlit as st

API = "http://127.0.0.1:8000"

st.set_page_config(page_title="Knowledge Assistant", page_icon="📚")
st.title("Document Knowledge Assistant")
st.caption("Answers are generated from uploaded documents.")

with st.sidebar:
    st.header("Knowledge base")
    uploaded = st.file_uploader("Upload PDF", type=["pdf"])
    if st.button("Index PDF", disabled=uploaded is None):
        r = requests.post(
            f"{API}/ingest",
            files={"file": (uploaded.name, uploaded.getvalue(), "application/pdf")},
            timeout=120,
        )
        if r.ok:
            st.success(f"Indexed {r.json()['chunks_indexed']} chunks.")
        else:
            st.error(r.text)

if "messages" not in st.session_state:
    st.session_state.messages = []

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

question = st.chat_input("Ask about your documents")
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Retrieving and generating..."):
            r = requests.post(
                f"{API}/chat", json={"question": question}, timeout=120
            )
            if r.ok:
                data = r.json()
                answer = data["answer"]
                st.markdown(answer)
                with st.expander("Retrieved sources"):
                    for source in data["sources"]:
                        st.write(source)
            else:
                answer = f"Request failed: {r.text}"
                st.error(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})
