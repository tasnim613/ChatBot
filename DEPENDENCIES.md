# Dependencies

Project Python version: 3.12 (shared by students A and B).

Every library installed directly in the project is justified and checked before installation.
Exact versions, including indirect dependencies, are pinned in `requirements.txt`.

## Direct dependencies

| Library | Version | Why | Checked on | Official repository |
| --- | --- | --- | --- | --- |
| ollama | 0.6.5 | talk to the local language model (Ollama) | 2026-12-05 | github.com/ollama/ollama-python |
| pdfplumber | 0.11.11 | read text and page count from PDF files (A, ingestion) | 2026-12-05 | github.com/jsvine/pdfplumber |

## Indirect dependencies

Installed automatically by `ollama`:

    ollama 0.6.5
    ├── httpx 0.29.0             sends HTTP requests to the Ollama server
    │   ├── httpcore 1.0.9       low-level HTTP connections
    │   │   └── h11 0.16.0       reads and writes the HTTP/1.1 protocol
    │   ├── anyio 4.16.0         asynchronous operations
    │   ├── certifi 2026.11.20   root certificates for HTTPS connections
    │   └── idna 3.21            internationalized domain names
    └── pydantic 2.14.4          validates the format of responses
        ├── pydantic_core 2.50.5      validation engine (compiled)
        ├── annotated-types 0.8.0     constraints on types
        ├── typing_extensions 4.16.0  recent typing features
        └── typing-inspection 0.4.5   type inspection at runtime

    | ollama | 0.6.5 | talk to the local language model (Ollama) | 2026-12-05 | github.com/ollama/ollama-python |
| pdfplumber | 0.11.11 | read text and page count from PDF files (A, ingestion) | 2026-12-05 | github.com/jsvine/pdfplumber |    

    Installed automatically by `pdfplumber`:

    pdfplumber 0.11.11
    ├── pdfminer.six 20260107      reads the text inside PDFs
    │   ├── charset-normalizer 3.5.3   detects text encodings
    │   └── cryptography 51.0.1        opens encrypted PDFs
    │       └── cffi 2.1.1             links Python to C code
    │           └── pycparser 3.12     reads C declarations
    ├── pypdfium2 5.15.2           renders PDF pages
    └── Pillow 13.0.0              handles images    

Total: 2 direct dependencies, 18 indirect, so 20 third-party libraries.

## Security checks

- pip-audit: no known vulnerabilities (2026-12-05)
- Dependabot: alerts enabled on the GitHub repository (2026-12-05)



| pdfplumber | 0.11.11 | read text and page count from PDF files (A, ingestion) | 2026-12-05 | github.com/jsvine/pdfplumber |