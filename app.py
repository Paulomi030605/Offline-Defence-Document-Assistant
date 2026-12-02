
import streamlit as st
import fitz
import re
from collections import Counter

st.set_page_config(
    page_title="Offline Defence Document Assistant",
    page_icon="🛡️",
    layout="wide"
)

ACRONYMS = {
    "DRDO": "Defence Research and Development Organisation",
    "ISRO": "Indian Space Research Organisation",
    "MoD": "Ministry of Defence",
    "IAF": "Indian Air Force",
    "HAL": "Hindustan Aeronautics Limited",
    "UAV": "Unmanned Aerial Vehicle",
    "AI": "Artificial Intelligence",
    "ML": "Machine Learning",
    "GPS": "Global Positioning System",
    "NATO": "North Atlantic Treaty Organization",
    "LCA": "Light Combat Aircraft"
}

STOP_WORDS = {
    "the", "and", "for", "that", "this", "with",
    "from", "was", "were", "are", "is", "has",
    "have", "had", "been", "being", "its", "their",
    "they", "them", "you", "your", "our", "but",
    "not", "also", "which", "who", "what", "when",
    "where", "how", "why", "will", "would", "could",
    "should", "can", "may", "might", "shall",
    "into", "over", "under", "after", "before",
    "about", "than", "then", "there", "here",
    "such", "more", "most", "some", "many",
    "other", "these", "those", "all", "any",
    "each", "both", "through", "during", "while",
    "its", "per", "as", "at", "by", "in", "on",
    "of", "to", "an", "a", "or", "be", "it"
}


def extract_text(file):
    pdf = fitz.open(stream=file.read(), filetype="pdf")

    pages = []

    for number, page in enumerate(pdf):
        pages.append({
            "page": number + 1,
            "text": page.get_text()
        })

    pdf.close()
    return pages


def detect_acronyms(text):
    found = {}

    for short, full in ACRONYMS.items():
        pattern = r"(?<!\w)" + re.escape(short) + r"(?!\w)"

        if re.search(pattern, text, re.IGNORECASE):
            found[short] = full

    return found


def create_summary(text):

    # Clean unnecessary spaces and line breaks
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'\b\d{1,3}\s+[ivx]+\b', ' ', text, flags=re.IGNORECASE)

    # Split document into sentences
    sentences = re.split(r'(?<=[.!?])\s+', text)

    clean_sentences = []

    for sentence in sentences:
        sentence = sentence.strip()

        words = re.findall(r'\b[a-zA-Z]{3,}\b', sentence)

        # Ignore very short or noisy sentences
        if len(words) < 8:
            continue

        if len(sentence) > 600:
            continue

        clean_sentences.append(sentence)

    if not clean_sentences:
        return "Not enough readable text for summary."

    # Calculate important word frequency
    all_words = []

    for sentence in clean_sentences:
        words = re.findall(r'\b[a-zA-Z]{3,}\b', sentence.lower())

        for word in words:
            if word not in STOP_WORDS:
                all_words.append(word)

    if not all_words:
        return "Not enough meaningful text for summary."

    frequency = Counter(all_words)

    max_frequency = max(frequency.values())

    for word in frequency:
        frequency[word] /= max_frequency

    # Score every sentence
    scored_sentences = []

    for index, sentence in enumerate(clean_sentences):

        words = re.findall(r'\b[a-zA-Z]{3,}\b', sentence.lower())

        useful_words = [
            word for word in words
            if word not in STOP_WORDS
        ]

        if not useful_words:
            continue

        score = sum(
            frequency.get(word, 0)
            for word in useful_words
        )

        score = score / len(useful_words)

        scored_sentences.append(
            (score, index, sentence)
        )

    # Select top 8 important sentences
    scored_sentences.sort(
        key=lambda item: item[0],
        reverse=True
    )

    selected = scored_sentences[:8]

    # Restore original document order
    selected.sort(key=lambda item: item[1])

    summary = "\n\n".join(
        item[2] for item in selected
    )

    return summary


def find_answer(question, pages):

    keywords = set(
        re.findall(r'\b[a-zA-Z]{3,}\b', question.lower())
    )

    stop_words = {
        "what", "when", "where", "which", "who",
        "why", "how", "the", "and", "for", "are",
        "was", "is", "about", "does"
    }

    keywords -= stop_words

    results = []

    for page in pages:

        sentences = re.split(
            r'(?<=[.!?])\s+',
            page["text"]
        )

        for sentence in sentences:

            words = set(
                re.findall(
                    r'\b[a-zA-Z]{3,}\b',
                    sentence.lower()
                )
            )

            score = len(
                keywords.intersection(words)
            )

            if score > 0:
                results.append(
                    (score, page["page"], sentence.strip())
                )

    results.sort(
        key=lambda item: item[0],
        reverse=True
    )

    if not results:
        return "No relevant information found."

    return "\n\n".join(
        f"Page {page}: {sentence}"
        for score, page, sentence in results[:5]
    )


# MAIN APPLICATION

st.title("🛡️ Offline Defence Document Assistant")

st.markdown(
    "### PDF Analysis | Text Extraction | Acronym Detection | Summary"
)

st.divider()

st.info(
    "Upload a Defence or Government PDF document "
    "to analyze it offline."
)

uploaded_file = st.file_uploader(
    "Upload your PDF",
    type=["pdf"]
)

if uploaded_file:

    try:
        pages = extract_text(uploaded_file)

        full_text = "\n".join(
            p["text"] for p in pages
        )

        if not full_text.strip():

            st.error(
                "No readable text found. "
                "This may be a scanned PDF."
            )

        else:

            st.success("PDF processed successfully!")

            col1, col2, col3 = st.columns(3)

            col1.metric("Total Pages", len(pages))
            col2.metric("Total Words", len(full_text.split()))
            col3.metric("Characters", len(full_text))

            tab1, tab2, tab3, tab4 = st.tabs([
                "Extracted Text",
                "Summary",
                "Acronyms",
                "Ask Questions"
            ])

            with tab1:

                st.subheader("Extracted PDF Text")

                for page in pages:

                    with st.expander(
                        f"Page {page['page']}"
                    ):
                        st.write(page["text"])

            with tab2:

                st.subheader("Document Summary")

                summary = create_summary(full_text)

                st.write(summary)

                st.download_button(
                    "Download Summary",
                    summary,
                    file_name="defence_document_summary.txt",
                    mime="text/plain"
                )

            with tab3:

                st.subheader("Detected Acronyms")

                found = detect_acronyms(full_text)

                if found:

                    for short, full in found.items():
                        st.write(f"**{short}**: {full}")

                else:

                    st.warning("No known acronyms found.")

            with tab4:

                st.subheader("Ask Questions")

                question = st.text_input(
                    "Enter your question about the PDF"
                )

                if st.button("Find Answer"):

                    if question.strip():

                        answer = find_answer(
                            question, pages
                        )

                        st.write(answer)

                    else:

                        st.warning(
                            "Please enter a question."
                        )

    except Exception as e:

        st.error(f"Error: {e}")

else:

    st.warning("Please upload a PDF document.")

st.divider()

st.caption(
    "Offline Defence Document Assistant | Developed using Python"
)
