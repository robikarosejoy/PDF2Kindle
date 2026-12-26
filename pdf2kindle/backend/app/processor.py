from pathlib import Path
import re
import uuid
import html
import json
import fitz
from ebooklib import epub
from bs4 import BeautifulSoup

OUTPUT_DIR = Path(__file__).resolve().parents[1] / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def clean_text(value: str) -> str:
    value = value.replace("\x00", " ")
    value = re.sub(r"[ \t]+", " ", value)
    value = re.sub(r"\n{3,}", "\n\n", value)
    return value.strip()

def looks_like_heading(line: str, max_len: int = 100) -> bool:
    s = line.strip()
    if not s or len(s) > max_len:
        return False
    patterns = [
        r"^(?:\d+(?:\.\d+)*\.?\s+).{2,}$",
        r"^(?:Chapter|CHAPTER)\s+\d+",
        r"^(?:Summary|References|Bibliography|Appendix|Learning objectives|Contents of this module)$",
    ]
    return any(re.match(p, s, re.I) for p in patterns)

def extract_pdf(pdf_path: Path, job_dir: Path):
    doc = fitz.open(pdf_path)
    pages = []
    total_words = 0
    visual_dir = job_dir / "original_pages"
    visual_dir.mkdir(parents=True, exist_ok=True)

    for index, page in enumerate(doc):
        raw = page.get_text("text", sort=True)
        text = clean_text(raw)
        words = re.findall(r"\b[\w'-]+\b", text)
        total_words += len(words)

        # Render source pages as visual references so diagrams/tables are not lost.
        pix = page.get_pixmap(matrix=fitz.Matrix(1.25, 1.25), alpha=False)
        image_name = f"page_{index+1:03}.jpg"
        pix.save(visual_dir / image_name)
        pages.append({
            "number": index + 1,
            "text": text,
            "image": image_name,
            "words": len(words),
        })
    return doc, pages, total_words

def build_sections(pages):
    sections = []
    current = {"title": "Introduction", "paragraphs": []}

    for page in pages:
        for raw_line in page["text"].splitlines():
            line = clean_text(raw_line)
            if not line:
                continue
            # Skip recurring page furniture where possible.
            if re.match(r"^Module\s+\d+\s*\|", line, re.I):
                continue
            if re.match(r"^PBCNT\d+\s*\|", line, re.I):
                continue
            if looks_like_heading(line):
                if current["paragraphs"] or current["title"] != "Introduction":
                    sections.append(current)
                current = {"title": line, "paragraphs": []}
            else:
                current["paragraphs"].append(line)

    if current["paragraphs"] or not sections:
        sections.append(current)

    # Merge short adjacent fragments only by keeping them as paragraphs; do not discard source text.
    return sections

def make_html_preview(title, author, sections, pages, job_dir):
    chunks = [
        "<!doctype html><html><head><meta charset='utf-8'>",
        f"<title>{html.escape(title)}</title>",
        """<style>
        body{font-family:Georgia,serif;max-width:850px;margin:40px auto;padding:0 22px;line-height:1.65;color:#222}
        h1,h2{font-family:Arial,sans-serif;line-height:1.25} h1{font-size:2.2rem}
        h2{margin-top:2.2rem;border-bottom:1px solid #ddd;padding-bottom:.4rem}
        .meta{color:#666;margin-bottom:2rem}.page{margin:2rem 0;padding:1rem;background:#f5f5f5}
        .page img{max-width:100%;height:auto;display:block;margin:auto}
        </style></head><body>""",
        f"<h1>{html.escape(title)}</h1><div class='meta'>By {html.escape(author)}</div>",
        "<h2>Contents</h2><ol>"
    ]
    for i, section in enumerate(sections):
        chunks.append(f"<li><a href='#section-{i}'>{html.escape(section['title'])}</a></li>")
    chunks.append("</ol>")
    for i, section in enumerate(sections):
        chunks.append(f"<section id='section-{i}'><h2>{html.escape(section['title'])}</h2>")
        for para in section["paragraphs"]:
            chunks.append(f"<p>{html.escape(para)}</p>")
        chunks.append("</section>")
    chunks.append("<h2>Original PDF pages (visual reference)</h2>")
    for page in pages:
        rel = f"original_pages/{page['image']}"
        chunks.append(f"<div class='page'><p>Original page {page['number']}</p><img src='{rel}' alt='Original PDF page {page['number']}'></div>")
    chunks.append("</body></html>")
    preview_path = job_dir / "preview.html"
    preview_path.write_text("\n".join(chunks), encoding="utf-8")
    return preview_path

def create_epub(title, author, sections, pages, job_dir, job_id):
    book = epub.EpubBook()
    book.set_identifier(f"pdf2kindle-{job_id}")
    book.set_title(title)
    book.set_language("en")
    book.add_author(author)

    style = """
    body { font-family: serif; line-height: 1.5; }
    h1 { font-size: 1.6em; }
    p { text-align: justify; }
    .source-page { text-align: center; }
    .source-page img { max-width: 100%; height: auto; }
    """
    nav_css = epub.EpubItem(
        uid="style_nav", file_name="style/nav.css", media_type="text/css", content=style
    )
    book.add_item(nav_css)

    chapters = []
    for i, section in enumerate(sections):
        body = [f"<h1>{html.escape(section['title'])}</h1>"]
        for para in section["paragraphs"]:
            body.append(f"<p>{html.escape(para)}</p>")
        chapter = epub.EpubHtml(
            title=section["title"][:100] or f"Section {i+1}",
            file_name=f"section_{i+1}.xhtml",
            lang="en"
        )
        chapter.content = "<html><head><link rel='stylesheet' type='text/css' href='style/nav.css'/></head><body>" + "".join(body) + "</body></html>"
        chapter.add_item(nav_css)
        book.add_item(chapter)
        chapters.append(chapter)

    # Add original page images to preserve diagrams and complex page layouts.
    visual_chapter = epub.EpubHtml(
        title="Original PDF Pages",
        file_name="original_pages.xhtml",
        lang="en"
    )
    visual_body = ["<h1>Original PDF Pages</h1><p>These page images preserve the source document's diagrams, tables and layout for reference.</p>"]
    for page in pages:
        image_path = job_dir / "original_pages" / page["image"]
        image_item = epub.EpubItem(
            uid=f"page-image-{page['number']}",
            file_name=f"images/{page['image']}",
            media_type="image/jpeg",
            content=image_path.read_bytes()
        )
        book.add_item(image_item)
        visual_body.append(
            f"<h2>Page {page['number']}</h2><div class='source-page'><img src='images/{page['image']}' alt='Original page {page['number']}' /></div>"
        )
    visual_chapter.content = "<html><head><link rel='stylesheet' type='text/css' href='style/nav.css'/></head><body>" + "".join(visual_body) + "</body></html>"
    visual_chapter.add_item(nav_css)
    book.add_item(visual_chapter)

    book.toc = tuple(chapters + [visual_chapter])
    book.spine = ["nav"] + chapters + [visual_chapter]
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())

    output_path = job_dir / f"{job_id}.epub"
    epub.write_epub(str(output_path), book)
    return output_path

def validate_epub(epub_path: Path):
    issues = []
    try:
        book = epub.read_epub(str(epub_path))
        items = book.get_items()
        if not items:
            issues.append("EPUB contains no readable items.")
        if not book.get_metadata("DC", "title"):
            issues.append("Missing title metadata.")
        if not book.get_metadata("DC", "language"):
            issues.append("Missing language metadata.")
        html_items = [item for item in items if item.get_type() == 9]
        if not html_items:
            issues.append("No XHTML content documents found.")
    except Exception as exc:
        issues.append(f"EPUB could not be reopened: {exc}")
    return {"valid": len(issues) == 0, "issues": issues}

def process_pdf(pdf_path: Path, title: str, author: str):
    job_id = uuid.uuid4().hex[:10]
    job_dir = OUTPUT_DIR / job_id
    job_dir.mkdir(parents=True, exist_ok=True)

    doc, pages, total_words = extract_pdf(pdf_path, job_dir)
    sections = build_sections(pages)
    preview_path = make_html_preview(title, author, sections, pages, job_dir)
    epub_path = create_epub(title, author, sections, pages, job_dir, job_id)
    validation = validate_epub(epub_path)

    report = {
        "job_id": job_id,
        "title": title,
        "author": author,
        "pages": len(pages),
        "words": total_words,
        "sections": len(sections),
        "epub_size_bytes": epub_path.stat().st_size,
        "validation": validation,
        "notes": [
            "Heading detection is heuristic; inspect the preview.",
            "Original page images are included to preserve visual content.",
            "This tool prepares a KDP-ready file but does not submit to Amazon."
        ]
    }
    report_path = job_dir / "report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report, epub_path, preview_path, report_path
