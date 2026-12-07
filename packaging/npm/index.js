'use strict';

// Tables are loaded on first access, so requiring the package is cheap.
const lazy = (file) => {
  let cache;
  return () => (cache ??= require(`./data/${file}.json`));
};
const entries = lazy('entries');
const interpretations = lazy('interpretations');

module.exports = {
  get entries() { return entries(); },
  get interpretations() { return interpretations(); },
  /** Find an entry by id ("zoological-garden") or headword ("Zoological Garden"), case-insensitive. */
  entry(query) {
    const q = String(query).trim().toLowerCase();
    return entries().find((e) => e.id === q || e.headword.toLowerCase() === q);
  },
};
