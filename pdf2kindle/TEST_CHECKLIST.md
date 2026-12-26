# Test checklist

## Local application
- [ ] Backend health endpoint returns `{"status":"ok","service":"PDF2Kindle"}`.
- [ ] Frontend opens at the Vite URL.
- [ ] Upload a valid text-based PDF.
- [ ] Reject a non-PDF file and a file with a non-PDF signature.
- [ ] Confirm page, word and section counts are displayed.
- [ ] Open the HTML preview and confirm original page images load.
- [ ] Download the EPUB and open it in an EPUB reader / Kindle Previewer.
- [ ] Confirm the JSON report downloads.
- [ ] Test a long original filename.
- [ ] Test a scanned PDF and confirm the OCR limitation is documented.

## KDP handoff (requires author's account)
- [ ] Confirm publishing rights and metadata.
- [ ] Prepare a cover that meets current KDP requirements.
- [ ] Upload EPUB and cover in KDP.
- [ ] Review the KDP preview and warnings.
- [ ] Complete pricing/rights declarations and submit using the account holder's authorization.
- [ ] Capture submission confirmation/status.

Do not mark the KDP handoff complete until the final submission is actually confirmed in KDP.
