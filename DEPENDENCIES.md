# Dependencies

Project Python version: 3.12 (shared by students A and B).

Every library installed directly in the project is justified and checked before installation.
Exact versions, including indirect dependencies, are pinned in `requirements.txt`.
Always regenerate it in UTF-8 with: `cmd /c "pip freeze > requirements.txt"`.

## Direct dependencies

| Library | Version | Why | Checked on | Official repository |
| --- | --- | --- | --- | --- |
| ollama | 0.6.5 | talk to the local language model (Ollama) | 2026-12-05 | github.com/ollama/ollama-python |
| pdfplumber | 0.11.11 | read text and page count from PDF files (A, ingestion) | 2026-12-05 | github.com/jsvine/pdfplumber |
| fastapi | 0.165.2 | HTTP API of the chatbot (endpoints, request validation) | 2026-12-05 | github.com/fastapi/fastapi |
| uvicorn | 0.55.0 | server that runs the API | 2026-12-05 | github.com/encode/uvicorn |
| sentence-transformers | 6.3.0 | turn chunks and questions into embeddings (A, ingestion) | 2026-12-10 | github.com/UKPLab/sentence-transformers |
| chromadb | <version> | store the embeddings and find the closest chunks (A, ingestion) | 2026-12-10 | github.com/chroma-core/chroma |

## Indirect dependencies

Installed automatically by the direct dependencies. A library used by several of them is listed once, then marked "(see above)".

Installed automatically by `ollama`:

```text
ollama 0.6.5
├── httpx 0.29.0             sends HTTP requests to the Ollama server
│   ├── httpcore 1.0.9       low-level HTTP connections
│   │   └── h11 0.16.0       reads and writes the HTTP/1.1 protocol
│   ├── anyio 4.16.0         asynchronous operations
│   ├── certifi 2026.11.20   root certificates for HTTPS connections
│   └── idna 3.21            internationalized domain names
└── pydantic 2.14.4          validates the format of data
    ├── pydantic_core 2.50.5      validation engine (compiled)
    ├── annotated-types 0.8.0     constraints on types
    ├── typing_extensions 4.16.0  recent typing features
    └── typing-inspection 0.4.5   type inspection at runtime
```

Installed automatically by `pdfplumber`:

```text
pdfplumber 0.11.11
├── pdfminer.six 20260107      reads the text inside PDFs
│   ├── charset-normalizer 3.5.3   detects text encodings
│   └── cryptography 51.0.1        opens encrypted PDFs
│       └── cffi 2.1.1             links Python to C code
│           └── pycparser 3.12     reads C declarations
├── pypdfium2 5.15.2           renders PDF pages
└── Pillow 13.0.0              handles images
```

Installed automatically by `fastapi`:

```text
fastapi 0.165.2
├── starlette 1.10.0           web framework FastAPI is built on (routing, requests, responses)
│   └── anyio (see above)
├── annotated-doc 0.0.7        documentation of API parameters
├── opentelemetry-api 1.46.1   telemetry interface (traces, metrics); inactive, see note below
│   └── typing_extensions (see above)
├── pydantic (see above)       validation of requests and responses
└── typing_extensions (see above)
```

Installed automatically by `uvicorn`:

```text
uvicorn 0.55.0
├── click 8.5.1                command-line options (e.g. --reload)
└── h11 (see above)            HTTP/1.1 protocol
```

Total: 4 direct dependencies, 22 indirect, so 26 third-party libraries.

Note on `opentelemetry-api`: it appeared with FastAPI without being requested directly, so it was checked
(`pip show opentelemetry-api`: required by fastapi, Apache-2.0 license, official repository
github.com/open-telemetry/opentelemetry-python). OpenTelemetry is a standard for collecting telemetry
(traces, metrics). The API package alone records and sends nothing; data only leaves the machine if an
OpenTelemetry SDK and an exporter are installed and configured, which is not the case in this project.

## Security checks

- pip-audit on 12 libraries: no known vulnerabilities (2026-12-05)
- pip-audit on 20 libraries, after pdfplumber: no known vulnerabilities (2026-12-05)
- pip-audit on 26 libraries, after fastapi and uvicorn: no known vulnerabilities (2026-12-05)
- Dependabot: alerts enabled; GitHub dependency graph reads all dependencies from `requirements.txt` (2026-12-05)