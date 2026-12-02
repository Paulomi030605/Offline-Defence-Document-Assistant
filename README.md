# 🛡️ Offline Defence Document Assistant

## Project Overview

The Offline Defence Document Assistant is a Python-based application designed to analyze Defence and Government PDF documents without requiring an internet connection.

It extracts text, identifies known defence-related acronyms, generates document summaries and finds relevant information based on user questions.

## Technologies Used

- Python
- Streamlit
- PyMuPDF (fitz)
- Regular Expressions
- Collections (Counter)

## Main Features

1. **PDF Upload:** Upload Defence and Government PDF files.
2. **Text Extraction:** Extract readable text from PDF documents.
3. **Document Summary:** Generate extractive summaries.
4. **Acronym Detection:** Identify known acronyms and display their full forms.
5. **Question Answering:** Search relevant sentences from the uploaded PDF.
6. **Page Statistics:** Display total pages, words and characters.
7. **Download Summary:** Download the generated summary as a text file.

## Project Structure

```text
Defence SLM/
│
├── app.py
├── README.md
└── venv/
```

## Installation

Install the required libraries:

```bash
pip install streamlit pymupdf
```

## Run the Application

```bash
streamlit run app.py
```

## How to Use

1. Run the application.
2. Upload a Defence or Government PDF.
3. View extracted text.
4. Generate and download the document summary.
5. Detect Defence-related acronyms.
6. Ask questions about the uploaded document.

## Project Limitations

- The summarization method is extractive, not a generative AI model.
- Acronym detection uses a predefined dictionary.
- Question answering uses keyword matching.
- Scanned PDFs may require OCR for text extraction.

## Conclusion

The Offline Defence Document Assistant provides a simple offline solution for extracting, summarizing and searching information from Defence and Government PDF documents using Python.

**Developed using Python and Streamlit.**