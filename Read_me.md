# 📚 Library Brain — Auto Book Sorter

Automatically organizes large ebook libraries using rules, learning, and AI classification.

## Features

* Recursive archive extraction
* Multi-pass classification (rules + learning + AI)
* Automatic folder organization
* Duplicate detection + cleanup
* Resume support (checkpointing)

## Usage

```bash
python main.py --live-run --fresh
```

## Safe Mode

Runs in preview mode by default:

```bash
python main.py
```

## Requirements

* Python 3.10+
* Optional: LM Studio (for AI classification)

## Notes

* First pass = biggest gains
* Re-run on Unsorted for better results
* Check `_review` or `_unknown` folders for edge cases

##extra. two utility files, 
recursive_unzip.py
deduper.py