# Entity resolution — notes

By Aventure Cloud.

- Rules before scores: a shared tax id settles identity; conflicting
  tax ids veto a merge no similarity score may override.
- Three bands, not two. The review band is where stewards earn their
  keep and where precision is protected.
- Transitive merges are the silent killer: A=B and B=C can still make
  A and C different legal entities. Check the finished cluster.
- Measure with labelled pairs: precision (of merges made, how many
  were right) matters more than recall when merges are hard to undo.
