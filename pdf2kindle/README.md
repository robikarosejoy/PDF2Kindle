# PDF2Kindle — Ahmed's assessment project

A local web application that converts a PDF into a structured EPUB and preview package for review before submission through Amazon Kindle Direct Publishing (KDP).

## What is implemented

- React + Vite web interface for PDF upload and book title/author entry.
- FastAPI backend for file validation and processing.
- PyMuPDF text extraction and page rendering.
- Heuristic heading/section detection and EPUB generation with a table of contents.
- Original PDF page images included in the EPUB as a visual appendix.
- HTML preview, downloadable EPUB and JSON processing report.
- EPUB structure validation.
- Preview image serving and short UUID-based temporary upload filenames.

## Important scope boundary

This application **does not automatically log in to KDP or publish a book**. Amazon KDP requires the account holder to sign in, confirm rights and publishing details, enter pricing/territories and submit the title. The app prepares the EPUB for that human-reviewed submission step. Do not describe the project as an automatic Kindle publisher.

A real end-to-end submission still requires Ahmed to upload the generated EPUB through his own KDP account and click the final submission button. Amazon's review time is outside the app's control.

## Requirements

- Python 3.10 or newer
- Node.js 18 or newer and npm
- Windows, macOS or Linux

## Run on Windows (PowerShell)

### Backend — Terminal 1

```powershell
cd pdf2kindle\backend
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` and activate again.

Check the backend at `http://127.0.0.1:8000/api/health`. It should return `{"status":"ok","service":"PDF2Kindle"}`.

### Frontend — Terminal 2

```powershell
cd pdf2kindle\frontend
npm install
npm run dev
```

Open the Vite URL, normally `http://localhost:5173`. Keep both terminals running. The frontend uses the same hostname as the browser URL to reach port 8000.

## Run on macOS/Linux

Backend:

```bash
cd pdf2kindle/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Frontend (new terminal):

```bash
cd pdf2kindle/frontend
npm install
npm run dev
```

## KDP submission workflow (manual account step)

1. Upload a PDF in PDF2Kindle and enter the correct book title and author.
2. Generate the EPUB; inspect the HTML preview, section breaks, images and report.
3. Download the EPUB.
4. Open it in Kindle Previewer and inspect it on the available device layouts. Correct any formatting problems before proceeding.
5. Sign in to the author's KDP account at https://kdp.amazon.com/.
6. Create a Kindle eBook title and enter the title, author, description, language, publishing rights, keywords, categories and other requested details.
7. Upload the EPUB manuscript and a suitable cover image prepared by the author. This app does not generate a professional KDP cover.
8. Use KDP's previewer and resolve any warnings.
9. Complete territories, pricing, tax/rights declarations and the final submission using the account holder's own judgement and authorization.
10. Save the KDP confirmation/status for the assessment demo. Amazon review/approval is separate and not guaranteed within 120 minutes.

## Technology and cost rationale

| Component | Choice | Reason | Direct software/API cost for local prototype |
|---|---|---|---|
| Frontend | React + Vite | Lightweight browser interface and fast local development | Free, open source |
| Backend | FastAPI + Uvicorn | Simple Python API for file upload and processing | Free, open source |
| PDF extraction/rendering | PyMuPDF | Local extraction and page rendering without a paid document API | Free to use under its license; review license obligations for distribution |
| EPUB generation | EbookLib | Creates EPUB files in Python | Free, open source |
| Preview | Generated HTML | No external preview service required | No additional service cost |
| Publishing | Amazon KDP website | Official publishing workflow | No app API fee; KDP commercial terms/royalties and account requirements apply |

The prototype runs locally and does not require a paid AI API, hosted database or cloud compute. Runtime, storage, internet and any optional design/cover services are not included in the zero-software-cost estimate.

## Known limitations

- Heading detection is heuristic; review chapter boundaries.
- Scanned PDFs without an embedded text layer need OCR; OCR is not included.
- Complex tables, equations, columns and layouts may need manual correction.
- Original page images preserve visual reference but increase EPUB size and do not replace accessibility checks.
- The app does not generate a commercial cover, write marketing copy, authenticate with KDP, upload files to KDP or click final submission.
- EPUB structural validation is not the same as KDP acceptance.

## Project structure

```text
pdf2kindle/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   └── processor.py
│   ├── output/          # created automatically at runtime
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json
│   └── src/
│       ├── main.jsx
│       └── style.css
├── sample_input/
│   └── Module2.pdf
├── README.md
├── KDP_SUBMISSION_GUIDE.md
└── TEST_CHECKLIST.md
```
