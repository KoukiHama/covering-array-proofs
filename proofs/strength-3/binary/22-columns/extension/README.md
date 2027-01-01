# Nineteen tests suffice for 21 and 22 factors

[upper22.txt](data/upper22.txt) is a strength-three binary array with 19 rows and 22 columns. Each of the 1,540 triples has eight distinct words. Its first 21 columns have all 10,640 interactions. The [18-row exclusion](../../21-columns/marked-extension/certificates/ROBUST.md) gives the matching lower bound for 21. Deleting columns and repeating rows then establish $\operatorname{CAN}(3,21,2)=\operatorname{CAN}(3,22,2)=19$.

These two exact values were [reported previously](../../../../../SOURCES.md). They are included for reproduction and to test both the positive and the negative sides of a search.

~~~sh
python3 verify.py --columns 22
~~~

To check just the two upper bounds without compiling, use `python3 verify.py --columns 22 --quick`. The verifier projects all triples and compares the complete set of eight words on each.

## Origin of this particular witness

The first ten columns are the agreeing prefix at zero-based index 26 in the sorted five-edge catalogue of the [26-column computation](../../26-columns/projection/certificates/PROOF.md). This record has ten columns of weight nine. Both designated rows are all ones on the prefix. A search with no additional short columns and target 22 found a completion. It is not necessary to assume the 26-column lower bound to check this witness.

To regenerate it from the repository root, start with a **new** output directory.

~~~sh
python3 verify.py --columns 26 --quick --output run26
python3 verify.py --columns 22 --quick --from-prefix run26/projection26
~~~

The second command checks the prefix against the positive control after a change of bit positions and sorts the rows. It then recompiles the ordinary extension program, runs the search on just that record and compares the recovered array byte for byte with the witness. Bits of each column are read from low to high. The SHA-256 digest of the 19-line text file is `1646c8a855a81822baff67ea234a25c5d48dac5b5a3d6b213cb37aa2a2036ad5`.
