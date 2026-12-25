# Classical book OCR review toolkit

Local research preview for five editions in six scans. No texts, downloads, charts, trained models or production configuration are included. Supply your own authorized inputs. Run on Linux with Python 3.12. The reader works offline. The reader itself contains OCR text once generated, so keep the entire working directory private.

## Inputs

Create a working directory outside the code folder. For each ID in BOOKS in export_classical_books.py, place the scan in pdf/ID.pdf and its Internet Archive metadata in metadata/ID.json. The OCR step verifies the original PDF checksum. Put English (eng) and Hindi (hin) traineddata from Tesseract tessdata_fast in models/ and tessdata_best in best/. Check the licensing of your own sources and dependencies before distributing anything.

## Run

From the working directory, set CODE to the absolute path containing the Python files. Use an isolated virtual environment.

```sh
python3 -m venv env
. env/bin/activate
python -m pip install -r "$CODE/requirements.txt"
python "$CODE/classical_book_ocr.py" 4
python "$CODE/refine_classical_ocr.py" 4
python "$CODE/classical_reader.py" --previews
python "$CODE/export_classical_books.py"
python "$CODE/classical_reader.py"
python "$CODE/verify_classical_books.py"
```

Open review/index.html. Search covers the primary reading. The second reading is an alternative for comparison. Add corrections.json in the working directory to apply checked edits. It maps each ID:PDF_PAGE to an ordered list of [before, after] pairs. Each before string must occur exactly once. Regenerate the export and reader after edits. Retain the original scans and raw OCR. Treat failed exports as incomplete and rerun before use.

## Limitations

The current manifest targets six Archive identifiers. OCR confidence does not measure transcription accuracy. Paragraphs split at blank lines are candidates for human review. Verse numbers, Sanskrit, negation, compound conditions and chart diagrams need visual checks. No passage is promoted to a predictive rule here. This preview has no open-source license selected yet.
