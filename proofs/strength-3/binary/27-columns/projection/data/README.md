# The 20-row witness

[upper27.txt](upper27.txt) contains the **first 27 columns** of [Christopher Smolen's 20 by 28 binary strength-three array](https://github.com/chrispbsmolen/ca-tools/blob/efa8d0aa26462eeb19b9e3c9960a288f158b995b/table/arrays/CA_20_3_28_2.txt). We deleted column 28 and removed whitespace within rows, preserving every row and the order of the columns. The final newline is included.

- Source and construction credit goes to **Christopher Smolen**, [Covering Array Tools](https://coveringarraytools.org/ca/20/3/28/2/), 2026. The [construction](https://github.com/chrispbsmolen/ca-tools/tree/efa8d0aa26462eeb19b9e3c9960a288f158b995b/submissions/smolen-2026-11-t3-orbit-free/programs) builds on the group method of Meagher and Stevens (2005).
- Dataset citation is Christopher Smolen, *ca-tools: a maintained table of covering arrays, with checked arrays and the tools that verify them*, [DOI 10.5281/zenodo.24168008](https://doi.org/10.5281/zenodo.24168008). We used repository commit `efa8d0aa26462eeb19b9e3c9960a288f158b995b` and file blob `843eefdb5b401d0272339c714b8bced5dedda745`.
- The data are © 2026 Christopher Smolen and used under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [upstream data notice](LICENSE-DATA.txt). The same license applies to this projection. No endorsement by the original author is implied.

To reconstruct the witness from a local copy of the cited source, run

~~~sh
awk '{for (i=1; i<=27; ++i) printf "%s", $i; print ""}' CA_20_3_28_2.txt > projected.txt
cmp projected.txt upper27.txt
~~~

SHA-256 of `upper27.txt` is `3d7dc6b496c2dae75ac72eb233aab0138874f73e23ed310588794cd424d64f52`.
