# Lab Manual and Procedure Search System

This is the initial setup for a college Information Retrieval project. It contains sample Computer Networks and IT lab documents, a few simple text preprocessing helpers, a CSV loader, and basic tests.

The project uses Python and CSV files. Streamlit is included for a later website stage. At this stage there is **no positional index, phrase matching, search engine, ranking, keyword search, or website**.

## Project files

- `data/lab_documents.csv` — 42 sample lab manual documents.
- `phrase_search/preprocessing.py` — lowercase conversion, punctuation removal, and word splitting.
- `phrase_search/dataset_loader.py` — reads the CSV into a list of dictionaries.
- `tests/` — basic checks for the helper functions and CSV loader.

Each document has an ID, title, subject, and content. The sample text includes exact phrases and similar words in other orders so the dataset can be used in a later phrase search stage.

## Install dependencies (PowerShell)

Open PowerShell in the project folder and run:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
```

If PowerShell blocks activation, you can skip activation and use the virtual environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Run the tests

With the virtual environment activated, run:

```powershell
py -m pytest
```

Or, without activation:

```powershell
.\.venv\Scripts\python.exe -m pytest
```

No website command is provided yet because the website is part of a later stage.
