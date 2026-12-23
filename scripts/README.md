# Your Scripts Folder (`scripts/`)

Drop your script file in **any** of these formats directly into this folder:

* **Word Document:** `.docx` (e.g. `my_script.docx` or `episode1.docx`)
* **Plain Text / Markdown:** `.txt`, `.md`
* **PDF Document:** `.pdf`
* **JSON Screenplay Plan:** `.json`
* **Subtitles / Rich Text:** `.srt`, `.rtf`, `.html`

### How to Use It in GitHub Actions
1. Upload your file into `scripts/`.
2. Open **Actions -> Make a 3D Animation Video -> Run workflow**.
3. Set **`script_source`** to **`file`**, and optionally type your filename (e.g. `episode1.docx`) into **`script_file`** (if left blank, the newest file in `scripts/` is picked automatically).
4. You can also paste a direct file URL or raw text/JSON straight into **`custom_script`**.
