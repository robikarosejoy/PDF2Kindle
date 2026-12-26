from pathlib import Path
import shutil
from uuid import uuid4
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from .processor import process_pdf, OUTPUT_DIR

app = FastAPI(title="PDF2Kindle API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://192.168.1.8:5173",
    "https://pdf-2-kindle.vercel.app"
],
    allow_origin_regex=r"^http://(localhost|127\.0\.0\.1|192\.168\.\d{1,3}\.\d{1,3}):5173$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "PDF2Kindle"}

@app.post("/api/process")
async def process(
    file: UploadFile = File(...),
    title: str = Form("Untitled Book"),
    author: str = Form("Unknown Author")
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a PDF file.")
    temp_dir = OUTPUT_DIR / "_uploads"
    temp_dir.mkdir(parents=True, exist_ok=True)
    safe_name = f"{uuid4().hex}.pdf"
    source_path = temp_dir / safe_name
    with source_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        with source_path.open("rb") as check:
            if check.read(5) != b"%PDF-":
                raise HTTPException(status_code=400, detail="The uploaded file is not a valid PDF.")
        report, epub_path, preview_path, report_path = process_pdf(
            source_path, title.strip() or "Untitled Book", author.strip() or "Unknown Author"
        )
        return {
            **report,
            "epub_url": f"/api/download/{report['job_id']}/{epub_path.name}",
            "report_url": f"/api/download/{report['job_id']}/report.json",
            "preview_url": f"/api/preview/{report['job_id']}"
        }
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Processing failed: {exc}")
    finally:
        try:
            source_path.unlink(missing_ok=True)
        except Exception:
            pass

@app.get("/api/download/{job_id}/{filename}")
def download(job_id: str, filename: str):
    path = OUTPUT_DIR / job_id / Path(filename).name
    if not path.exists() or not path.is_file():
        raise HTTPException(status_code=404, detail="File not found.")
    return FileResponse(path, filename=path.name)

@app.get("/api/preview/{job_id}")
def preview(job_id: str):
    path = OUTPUT_DIR / job_id / "preview.html"
    if not path.exists():
        raise HTTPException(status_code=404, detail="Preview not found.")
    page = path.read_text(encoding="utf-8")
    page = page.replace("<head>", f'<head><base href="/api/preview/{job_id}/">', 1)
    return HTMLResponse(page)


@app.get("/api/preview/{job_id}/original_pages/{filename}")
def preview_image(job_id: str, filename: str):
    # Only serve image files from this job's generated original_pages folder.
    safe_name = Path(filename).name
    if safe_name != filename or not safe_name.lower().endswith((".jpg", ".jpeg", ".png")):
        raise HTTPException(status_code=400, detail="Invalid preview image name.")
    path = OUTPUT_DIR / job_id / "original_pages" / safe_name
    if not path.exists() or not path.is_file():
        raise HTTPException(status_code=404, detail="Preview image not found.")
    return FileResponse(path)
