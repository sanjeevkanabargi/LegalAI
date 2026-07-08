# Spark ETL Jobs

Processes legal documents using Apache Spark - a big data framework for handling large datasets.

## What is Spark?

Spark is a tool for processing large amounts of data quickly. It's used here to:
- Extract text from PDF documents
- Clean and normalize text
- Split documents into chunks for AI processing
- Extract metadata (case name, judge, dates)

## What do the jobs do?

### Document Processor (`jobs/document_processor.py`)
Main job that processes uploaded documents:
1. Reads documents from MinIO
2. Extracts text using PyMuPDF
3. Cleans HTML and legal text
4. Splits into chunks
5. Extracts metadata
6. Writes to PostgreSQL and Qdrant

## Processors (Step-by-step)

| File | What it does | Why it matters |
|------|--------------|----------------|
| `cleaner.py` | Removes extra whitespace, HTML tags | Makes text clean for AI |
| `chunker.py` | Splits documents into smaller pieces | Fits within AI token limits |
| `ocr.py` | Extracts text from scanned PDFs | Handles non-digital documents |

## How to run

```bash
# From the project root
cd spark

# Install dependencies
pip install -r requirements.txt

# Run the document processor job
spark-submit jobs/document_processor.py --input-path /data/input --output-path /data/output

# Run with custom chunk size
spark-submit jobs/document_processor.py --input-path /data/input --output-path /data/output --chunk-size 1500
```

## Project Structure

```
spark/
├── jobs/
│   └── document_processor.py  # Main job
├── processors/
│   ├── cleaner.py      # Text cleaning
│   ├── chunker.py      # Document chunking
│   └── ocr.py          # OCR extraction
├── utils/
│   ├── config.py       # Spark configuration
│   ├── database.py     # PostgreSQL connection
│   └── logging.py      # Logging setup
└── tests/
    ├── test_chunker.py
    └── test_cleaner.py
```

## For Junior Developers

**Common functions:**

### Cleaning text
```python
from processors.cleaner import clean_text

# Clean messy text
clean_text = clean_text("  Hello\n\nWorld  ")  # Returns "Hello World"
```

### Chunking documents
```python
from processors.chunker import chunk_text

# Split into chunks of 1000 characters
chunks = chunk_text(document_text, chunk_size=1000)
```

### OCR for scanned PDFs
```python
from processors.ocr import extract_text_from_pdf_page

# Extract text from scanned page
text = extract_text_from_pdf_page(scanned_pdf_bytes)
```

**Quick tips:**
- Run tests: `pytest tests/`
- Check code style: `make lint`
- Each processor does one thing well
- Jobs combine processors for full pipelines