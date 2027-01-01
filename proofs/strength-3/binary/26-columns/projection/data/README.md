# Construction and positive control

## 20 tests on 26 factors

[upper26.txt](upper26.txt) is the first 26 columns of [Christopher Smolen's published 20 × 28 array](https://github.com/chrispbsmolen/ca-tools/blob/efa8d0aa26462eeb19b9e3c9960a288f158b995b/table/arrays/CA_20_3_28_2.txt). We deleted columns 27 and 28 and removed spaces within each row. Rows and remaining columns are in their original order. The [full source citation and construction credit](../../../27-columns/projection/data/README.md) also apply to this projection.

© 2026 Christopher Smolen. The source data and this projection are provided under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [original data notice](../../../27-columns/projection/data/LICENSE-DATA.txt) and the [dataset DOI](https://doi.org/10.5281/zenodo.24168008). No endorsement is implied.

Reconstruct the file from the repository's 27-column projection, from this directory.

~~~sh
cut -c1-26 ../../../27-columns/projection/data/upper27.txt | cmp - upper26.txt
~~~

The SHA-256 digest is `caa6b61a025849c398b623b94040efb1e18c1ca891877af36c821abbbccf2c95`. The verifier also checks every triple of columns.

## A test of successful extension

[star19-control.txt](star19-control.txt) encodes ten agreeing columns on a row pair with two implicit all-one rows. It arose from rows 13 and 19 of a one-column extension of the [public 19-row BeatArXiv example](https://github.com/beatarxiv/beatarxiv/blob/main/papers/covering-array-t3-k21-v2/data/baseline.json). Its full bit pattern can also be regenerated solely from the five-edge enumeration. Take line 27 of `input5.txt`, with one-based line numbers. Map the original zero-based bit positions 0 through 9 to positions `8 2 6 5 0 1 7 3 9 4`, respectively. Sort the 17 resulting integers, retaining multiplicities, and prefix them with `R 10`.

Both extension programs must find a completion on 22 columns. This is a positive control for the search. The [19 × 22 witness](../../../22-columns/extension/data/upper22.txt) is generated directly from the unpermuted enumeration record. The negative proof for 26 uses every relevant record.

The BeatArXiv baseline uses the first 21 columns of the [Chateauneuf–Kreher construction in Christopher Smolen's table](https://github.com/chrispbsmolen/ca-tools/blob/42dafb1c08630cb6eb08112c91bfa21247ab808c/table/arrays/CA_19_3_22_2.txt), blob `9754d716aebeb7adc38584560f024013e047fd59`. This control selects and reorients agreeing columns of an extension, encodes the rows as integers and sorts the non-anchor rows. We distribute this control under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). For the source table, the [dataset citation](https://doi.org/10.5281/zenodo.24168008) and [notice](../../../27-columns/projection/data/LICENSE-DATA.txt) apply.
