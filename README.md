# Markdown Book Builder

Turn a UTF-8 Markdown file into a 6 × 9 inch PDF with page numbers, or into an
editable DOCX. The included `example.md` is a short synthetic sample.

**License: [MIT](LICENSE).**

## Screenshot

![Two pages of the example PDF produced by Markdown Book Builder](docs/screenshots/markdown-book-builder.png)

Rendered from the included example Markdown.

## Requirements

- Python 3.10 or newer
- ReportLab and python-docx, installed with the package

## Install

From a virtual environment:

```bash
python -m pip install .
```

## Quick start

```bash
bookbuilder example.md --format pdf
bookbuilder example.md --format docx
python -m unittest
```

Output is written beside the source file: `example.pdf` or `example.docx`.
An existing output file is never overwritten.

## Supported Markdown

The reader is line-based:

- `#`, `##`, and `###` headings
- Paragraphs
- Single-line quotes that start with `>`
- Flat lists. Every list item is rendered as a bullet.
- A standalone `\newpage`

Inline markup is kept as literal text. Images and tables are not rendered.

## Fonts

The PDF uses Times-Roman unless you pass a TrueType font:

```bash
bookbuilder example.md --format pdf --font /path/to/font.ttf
```

No fonts are bundled. The font must cover every character you need. There is
no automatic fallback and no complex text shaping. `--font` applies only to
PDF. DOCX uses the fonts available to the reader.

## License

MIT. See [LICENSE](LICENSE).
