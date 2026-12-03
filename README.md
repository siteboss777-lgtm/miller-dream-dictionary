---
license: cc0-1.0
language:
  - en
pretty_name: "Miller's Ten Thousand Dreams Interpreted (1901), structured"
size_categories:
  - 1K<n<10K
task_categories:
  - text-generation
  - text-retrieval
  - text-classification
tags:
  - dreams
  - dream-interpretation
  - folklore
  - public-domain
  - historical-text
  - 19th-century
  - dictionary
configs:
  - config_name: entries
    default: true
    data_files: data/entries.jsonl
  - config_name: interpretations
    data_files: data/interpretations.jsonl
---

# Miller's *Ten Thousand Dreams Interpreted* (1901), structured

Gustavus Hindman Miller's dream dictionary, *Ten Thousand Dreams Interpreted, or What's in a Dream* (1901), turned from a scanned plain text into clean, structured data: **2,261 entries** (Abandon to Zoological Garden), **5,126 interpretation paragraphs**, about 125,000 words, with the page of the 1901 edition and the book's own cross-references.

The book is in the public domain. This dataset is released under **CC0 1.0**: use it for anything, no attribution required.

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24792457.svg)](https://doi.org/10.5281/zenodo.24792457)

## Why

Miller's book is the source behind a large share of the dream meanings repeated online, usually without saying so and often changed beyond recognition. A structured copy makes it easy to check what Miller actually wrote, to compare later dream books against him, or to study how a popular 1901 text talks about luck, money, marriage and class.

## Files

| Config | File | Rows | One row is |
|---|---|---|---|
| `entries` (default) | `data/entries.jsonl`, `data/entries.csv` | 2,261 | a headword with its full text |
| `interpretations` | `data/interpretations.jsonl`, `data/interpretations.csv` | 5,126 | one paragraph of an entry, usually one dream situation and its meaning |

```python
from datasets import load_dataset

entries = load_dataset("npobognik/miller-dream-dictionary", "entries", split="train")
paragraphs = load_dataset("npobognik/miller-dream-dictionary", "interpretations", split="train")
```

The same files are on GitHub: [siteboss777-lgtm/miller-dream-dictionary](https://github.com/siteboss777-lgtm/miller-dream-dictionary).

```python
import pandas as pd

base = "https://raw.githubusercontent.com/siteboss777-lgtm/miller-dream-dictionary/master/data"
entries = pd.read_json(f"{base}/entries.jsonl", lines=True)
paragraphs = pd.read_json(f"{base}/interpretations.jsonl", lines=True)
```

### `entries`

| Field | Type | Description |
|---|---|---|
| `id` | string | URL-safe slug of the headword, unique (`zoological-garden`) |
| `headword` | string | As printed (`Zoological Garden`) |
| `letter` | string | First letter, A–Z |
| `page` | int or null | Page in the 1901 edition, from the book's index (null for 11 entries the index misses) |
| `text` | string | The whole entry, paragraphs separated by a blank line |
| `paragraphs` | list of strings | The same text split into paragraphs (JSONL only) |
| `paragraph_count` | int | Number of paragraphs |
| `see_also` | list of strings | Headwords the book points to in its footnotes (`See Diving and Bathing.`); in CSV joined with `; ` |
| `notes` | list of strings | The entry's footnotes as printed; in CSV joined with ` | ` |

Five entries are only cross-references and have no text of their own: Barrel, Convicted, Cords, Embarrassment, People.

### `interpretations`

| Field | Type | Description |
|---|---|---|
| `id` | string | `<entry id>#<position>` (`monkey#2`) |
| `entry_id` | string | `id` of the entry |
| `headword` | string | Headword of the entry |
| `position` | int | 1-based paragraph number within the entry |
| `text` | string | The paragraph |

Example:

```json
{"id": "monkey#2", "entry_id": "monkey", "headword": "Monkey", "position": 2,
 "text": "To see a dead monkey, signifies that your worst enemies will soon be removed."}
```

## How it was made

`scripts/build.py` (Python standard library only) reads a public-domain plain-text OCR of the 1901 edition, made in 1997 from a scan by Charles Keller, and:

1. keeps only the dictionary part, from the first entry to the index;
2. splits it into entries at the italic headwords (`_Abandon_.`), including four printed irregularly (Canary Birds, Cistern and Quoits start their text on the headword's line, Conspiracy has no full stop) and one (Swimming) whose italics were lost in the OCR — 2,261 headwords in all, five more than a simple split on the standard pattern finds;
3. drops the Bible epigraphs printed under each letter of the alphabet;
4. moves the numbered footnotes into `notes` and reads `See …` footnotes into `see_also`;
5. replaces the 1990s plain-text conventions with typography: ``` ``…'' ``` → “…”, `--` → —, `_italics_` → plain text;
6. reads the page numbers from the book's index, tolerating its OCR slips (`Devotion Devil` without a comma, `Lips; Liquor`, `Kegs` for `Keg`).

The wording of the entries is not corrected or modernised.

## Known limitations

- **OCR.** The text comes from 1990s OCR. Obvious mark-up was cleaned; spelling, including period spellings (`fulfilment`, `dispell`), is left as printed, and a few scanning errors may remain.
- **Page numbers** come from the book's own index. In three places the index is out of order (Future 253 / Gaiter 252, Horseshoe 295 / Horseradish 290, Pewter 437 / Phantom 433); the values are kept as printed. Eleven headwords are missing from the index.
- **The title's "ten thousand"** counts dream situations, not paragraphs; a paragraph often holds several.
- **Content.** This is a 1901 fortune-telling book, not research. It predicts illness, death, ruin and marriage, addresses "young women" with Victorian morals, and contains slurs and stereotypes of its time (for example in the entries Negro and Jew). It is kept unchanged as a historical document. If you use it to generate text for people today, filter or reframe these parts.

## Used in

The dream dictionary on [Mystika](https://mystika.today/dream-meanings/) shows Miller's entry next to each modern dream meaning, so readers can see what the 1901 book actually says ([in Spanish](https://mystika.today/es/suenos/)). The article [What Miller's dream book actually says](https://mystika.today/articles/what-millers-dream-book-actually-says/) counts how many entries warn of death, illness or enemies and how many promise good fortune.

## See also

- [Waite's The Pictorial Key to the Tarot (1910), structured](https://huggingface.co/datasets/npobognik/pictorial-key-to-the-tarot) ([GitHub](https://github.com/siteboss777-lgtm/pictorial-key-to-the-tarot), [DOI 10.5281/zenodo.24793391](https://doi.org/10.5281/zenodo.24793391)), a companion dataset from the same period: all 78 tarot cards with Waite's upright and reversed meanings.

## Citation

Archived on Zenodo: [10.5281/zenodo.24792457](https://doi.org/10.5281/zenodo.24792457) (all versions; v1.0 is [10.5281/zenodo.24792458](https://doi.org/10.5281/zenodo.24792458)).

```bibtex
@dataset{miller_dream_dictionary_structured,
  title     = {Miller's Ten Thousand Dreams Interpreted (1901), structured},
  author    = {{Mystika}},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.24792457},
  url       = {https://doi.org/10.5281/zenodo.24792457}
}
```

## License

The original text (1901) is in the public domain. The structuring, the cleaning and the script are dedicated to the public domain under [CC0 1.0](LICENSE).
