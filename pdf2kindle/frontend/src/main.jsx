import React, { useState } from "react";
import { createRoot } from "react-dom/client";
import "./style.css";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

function App() {
  const [file, setFile] = useState(null);
  const [title, setTitle] = useState("");
  const [author, setAuthor] = useState("");
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  async function submit(e) {
    e.preventDefault();
    setError("");
    setResult(null);
    if (!file) return setError("Choose a PDF file first.");
    const data = new FormData();
    data.append("file", file);
    data.append("title", title || file.name.replace(/\.pdf$/i, ""));
    data.append("author", author || "Unknown Author");
    setBusy(true);
    try {
      const response = await fetch(`${API}/api/process`, { method: "POST", body: data });
      const body = await response.json();
      if (!response.ok) throw new Error(body.detail || "Processing failed.");
      setResult(body);
    } catch (err) {
      setError(err.message + " — check that the backend is running on port 8000.");
    } finally {
      setBusy(false);
    }
  }

  return <main className="shell">
    <header className="top">
      <div className="logo">P</div>
      <div><div className="brand">PDF2Kindle</div><div className="tag">PDF to Kindle publishing workspace</div></div>
      <span className="local">LOCAL MVP</span>
    </header>

    <section className="hero">
      <p className="eyebrow">DOCUMENT CONVERSION WORKFLOW</p>
      <h1>Turn a PDF into a<br/><em>Kindle-ready book.</em></h1>
      <p className="sub">Extract, organize, convert and preview your document before preparing it for Kindle Direct Publishing.</p>
    </section>

    <section className="panel">
      <div className="panelHead"><div><h2>Start a new book</h2><p>Use your own PDF. Your file is processed locally by this app.</p></div><div className="step">01 / UPLOAD</div></div>
      <form onSubmit={submit}>
        <label className="drop">
          <input type="file" accept="application/pdf,.pdf" onChange={e => setFile(e.target.files[0] || null)} />
          <span className="fileIcon">PDF</span>
          <strong>{file ? file.name : "Choose a PDF document"}</strong>
          <small>{file ? `${(file.size / 1024 / 1024).toFixed(2)} MB selected` : "Click to browse · PDF format"}</small>
        </label>
        <div className="fields">
          <label>BOOK TITLE<input value={title} onChange={e => setTitle(e.target.value)} placeholder="e.g. Dynamic and Functional Modeling with UML"/></label>
          <label>AUTHOR<input value={author} onChange={e => setAuthor(e.target.value)} placeholder="Author name"/></label>
        </div>
        <button disabled={busy}>{busy ? "Processing document…" : "Generate Kindle book"} <span>→</span></button>
      </form>
      {error && <div className="error">{error}</div>}
    </section>

    <section className="steps">
      <div><b>02</b><strong>Extract & structure</strong><span>Read pages, detect sections and retain source visuals.</span></div>
      <div><b>03</b><strong>Build EPUB</strong><span>Create a navigable Kindle-compatible ebook file.</span></div>
      <div><b>04</b><strong>Review & export</strong><span>Preview content and download the publishing package.</span></div>
    </section>

    {result && <section className="result">
      <div className="success">✓ Book generated successfully</div>
      <h2>{result.title}</h2><p className="muted">By {result.author}</p>
      <div className="stats">
        <div><strong>{result.pages}</strong><span>PDF pages</span></div>
        <div><strong>{result.words.toLocaleString()}</strong><span>Words extracted</span></div>
        <div><strong>{result.sections}</strong><span>Detected sections</span></div>
        <div><strong>{(result.epub_size_bytes / 1024 / 1024).toFixed(2)} MB</strong><span>EPUB size</span></div>
      </div>
      <div className={`validation ${result.validation.valid ? "valid" : "invalid"}`}>
        {result.validation.valid ? "EPUB structure check passed" : "EPUB needs attention"}
        {result.validation.issues.map((issue, i) => <p key={i}>{issue}</p>)}
      </div>
      <div className="actions">
        <a href={API + result.epub_url}>Download EPUB ↗</a>
        <a className="secondary" href={API + result.preview_url} target="_blank" rel="noreferrer">Open book preview ↗</a>
        <a className="secondary" href={API + result.report_url}>Download report ↗</a>
      </div>
      <p className="notice">Before KDP submission: inspect the EPUB in Kindle Previewer, verify rights and metadata, then submit through your KDP account. This app does not automatically publish.</p>
    </section>}

    <footer>PDF2Kindle · Assessment prototype · No paid API required for core conversion</footer>
  </main>;
}

createRoot(document.getElementById("root")).render(<App />);
