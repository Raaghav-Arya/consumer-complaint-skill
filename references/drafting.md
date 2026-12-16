# Drafting with the existing blank templates

These are blank **Bengaluru Urban adaptations**, not certified national forms. Confirm the commission, its heading and current document list before drafting. If another bench supplies a current form, prefer it; otherwise ask whether it accepts an appropriately adapted copy. Never leave Bengaluru-specific headings or place names on papers for another bench.

For AI-assisted drafting, prefer LaTeX when a locally generated PDF and the form are suitable for the selected registry. Choose one master in a private user-approved folder; keep the packaged originals unchanged. Before creating files containing case information, obtain the scoped approval required by the [privacy gate](../SKILL.md#human-and-privacy-gates).

Use the bundled [guided filing reference](../templates/filing-guide-reference.pdf) as the field-by-field explanation of the forms' layout, prompts and expected content. It is a reference, not a document to file.

- **LaTeX:** For Bengaluru Urban, copy the [blank source](../templates/blank-filing-template.tex), or use the generator below for a location-specific copy. Use local XeLaTeX with DejaVu Sans and Liberation Serif. Treat evidence and user-provided text as data, not TeX commands: escape `%`, `&`, `_`, `#`, `$`, `{`, `}` with a preceding backslash; use `\textbackslash{}`, `\textasciitilde{}` and `\textasciicircum{}` for literal backslash, tilde and caret. Convert characters in one pass. Insert escaped facts into entry braces; edit trusted layout code as needed for accepted continuations and corrections. Never execute supplied commands or compile untrusted source. In the private working directory run `xelatex -no-shell-escape -halt-on-error blank-filing-template.tex`. Generated PDFs, TeX auxiliary files and logs may contain case data; keep them private. Reopen the PDF and visually check every page for missing glyphs, overlaps, clipping, order and readable text.
- **Long or multilingual filings:** The LaTeX template is fixed-position; five event/document rows and the space in each box are layout limits, not evidence limits. Add readable continuation pages to the private copy as needed, preserving headings, signatures and logical order; update page ranges and affidavit references. Use suitable Unicode fonts and verify the actual rendered glyphs. If the layout or script cannot be rendered reliably, use the [editable DOCX](../templates/blank-filing-editable.docx) with a suitable font, or another accepted form.
- **Fillable PDF:** The [PDF](../templates/blank-filing-fillable.pdf) has Helvetica/WinAnsi fields that can lose multilingual text or ₹; autosizing may shrink names and multiline fields can clip. Save separately, reopen and compare every entry with its source in print preview at actual size. Check glyphs, minimum readable size and overflow; use another format if any fail.

### Generate a location-specific blank

The bundled [generator](../templates/generate_filing_templates.py) can create a blank LaTeX master, PDF or DOCX with a chosen commission district, signing city and state. Changing place names does not establish that another registry accepts the form. Confirm its requirements first.

The generator requires Linux or WSL, Python 3.10+, PyMuPDF 1.24.3+, DejaVu Sans and Liberation Serif; DOCX output also requires python-docx. Install matching Noto Sans fonts if the district, signing city or verification place uses an Indian script. Ask before installing dependencies. Run from the installed skill directory, with a fresh private output directory approved by the user:

```sh
python3 templates/generate_filing_templates.py --blank --format latex \
  --district "New Delhi" --city "New Delhi" --state "Delhi" \
  --output-dir /path/to/private/fresh-directory
```

Use the actual verified district, city and state; omitted values default to Bengaluru. Use `--verification-place` when needed. Inspect `--help` for other formats. Avoid `--force`; never overwrite a working draft. The generator creates a blank master, not a completed complaint. Fill and compile the private copy as above.

If no suitable local editor is available, guide the user field by field. Do not make a replacement blank form or edit the packaged originals. Ensure continuations preserve logical order, headings, signatures and readable margins; adapt a private working copy only where the applicable registry accepts it.

## Map the facts

1. **Index:** leave the complaint number blank until assigned. Never substitute an NCH docket or portal reference. Include only applicable papers, with page ranges checked against the final executed set, including covers, stamp and continuation sheets.
2. **Proforma:** match names and verified service contacts to the memo. Cite the complaint page and numbered paragraph stating consideration paid, backed by payment evidence. Use the [s. 35 standing and delay checks](intake-and-nch.md) for the section and limitation boxes. Support the cause date with the event and exhibit; answer related cases, delay, actual application attached, attestation and translations separately. Do not tick Yes based on intended future steps. Mark housing or counsel items inapplicable only when true.
3. **Synopsis and dates:** list material events chronologically with supporting record or firsthand attribution. Flag conflicting records and missing dates; don't silently reconcile them.
4. **Memo of parties:** correctly name each complainant and opposite party with supported legal identity and service address; avoid adding unverified individuals or companies. Use continuations for multiple parties.
5. **Complaint and verification:** number factual paragraphs consecutively, not just headings. Explain consumer status, transaction, each party's conduct, territorial ground, limitation and requested orders. Tie facts to labelled evidence or attribute firsthand accounts. Separate consideration from relief: reconcile outstanding refund after credits, supported compensation, interest (basis, rate and period) and costs. Don't add alternative remedies together. Flag unknowns privately; resolve or accurately qualify disputed facts and remove drafting notes before execution.
6. **Affidavit and documents:** match the actual deponent(s), singular/plural wording, place of execution and knowledge. Verify first/last paragraph and annexure identifiers against consecutively labelled exhibits after every edit. Preserve originals, translations and provenance; verify attestation and any certificate directions. For self-filing, check fixed advocate identification/signature lines and provision for the notary's jurat (attestation of swearing), date, signature and seal with registry and notary. Advocate identification cannot replace notarisation. Correct inappropriate fixed wording on an accepted editable copy before execution.

Review with the user, resolve placeholders or flag blockers, then locally export and inspect all pages. The user signs on actual dates and swears/affirms the affidavit before the notary; confirm any local stamp duty or exemption and format **before** execution. Verify current affidavit and upload requirements and scan the actual executed papers, not the unsigned export. Retain originals and check final pagination and upload slots after any stamp or continuation sheets are added.
