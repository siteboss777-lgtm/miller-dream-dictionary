# miller-dream-dictionary

Gustavus Hindman Miller's dream dictionary *Ten Thousand Dreams Interpreted* (1901) as ready-to-use data: **2,261 entries** (Abandon to Zoological Garden) and **5,126 interpretation paragraphs**, with the page of the 1901 edition and the book's own cross-references. No dependencies; the book is in the public domain and the data is CC0.

Miller's book is the source behind a large share of the dream meanings repeated online. This package lets you check what he actually wrote, build a dream lookup, or compare later dream books against him.

```sh
npm install miller-dream-dictionary
```

```js
const miller = require('miller-dream-dictionary');

miller.entries.length;                // 2261
miller.entry('Monkey').paragraphs[0]; // 'To dream of a monkey, denotes that deceitful people will flatter you...'
miller.entry('monkey').page;          // 387
miller.interpretations.filter((p) => p.text.includes('snake')).length;
```

TypeScript types are included. Tables load on first access.

## Fields

`entries`: `id`, `headword`, `letter`, `page`, `text`, `paragraphs`, `paragraph_count`, `see_also`, `notes`.
`interpretations`: `id` (`monkey#2`), `entry_id`, `headword`, `position`, `text`.

Full documentation, known limitations and CSV files: [GitHub](https://github.com/siteboss777-lgtm/miller-dream-dictionary) · [Hugging Face](https://huggingface.co/datasets/npobognik/miller-dream-dictionary) · DOI [10.5281/zenodo.24792457](https://doi.org/10.5281/zenodo.24792457). Also for Python: `pip install miller-dream-dictionary`.

## Content note

This is a 1901 fortune-telling book, kept unchanged as a historical document. It predicts illness, death, ruin and marriage, addresses "young women" with Victorian morals, and contains slurs and stereotypes of its time. If you show it to people today, filter or reframe these parts. The dream dictionary on [Mystika](https://mystika.today/dream-meanings/) shows Miller's entry next to a modern, non-predictive reading of each dream ([in Spanish](https://mystika.today/es/suenos/)).

## License

The original text (1901) is in the public domain. The structuring is dedicated to the public domain under CC0 1.0.
