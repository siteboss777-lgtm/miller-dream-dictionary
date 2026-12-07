export interface Entry {
  /** URL-safe slug of the headword, unique ("zoological-garden"). */
  id: string;
  headword: string;
  letter: string;
  /** Page in the 1901 edition, from the book's index; null for 11 entries the index misses. */
  page: number | null;
  /** The whole entry, paragraphs separated by a blank line. */
  text: string;
  paragraphs: string[];
  paragraph_count: number;
  /** Headwords the book points to in its footnotes. */
  see_also: string[];
  notes: string[];
}

export interface Interpretation {
  /** "<entry id>#<position>" ("monkey#2"). */
  id: string;
  entry_id: string;
  headword: string;
  position: number;
  text: string;
}

export const entries: Entry[];
export const interpretations: Interpretation[];
export function entry(query: string): Entry | undefined;
