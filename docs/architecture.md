# Architecture

## In-memory inverted index

`PortfolioActivityIndex` accepts a validated immutable record describing a synthetic portfolio activity. It normalizes searchable text to lowercase alphanumeric tokens and keeps per-record term frequencies plus token-to-event postings. No database or external search service is used.

## Query semantics

Search requires at least one token and returns records containing every distinct query term. Relevance is the sum of those terms' frequencies; ties are broken by event ID. This yields repeatable results independent of insertion order for equal-scoring hits.

## Data boundary

Activity descriptions are capped at 240 characters. Only portfolio operations labels and amounts are indexed. The index is not persistent and should be populated with non-sensitive sample data; it neither executes financial actions nor accepts credentials or advice requests.
