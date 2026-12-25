# Reproduce and verify

## In easy words
Every file has a fingerprint, a long code worked out from the file. If one letter of a file changes, its code changes. One command checks all the codes, so anyone can see that nothing was altered after release.

## Check the download

```bash
sha256sum vidya-open-0.1.0.zip     # compare with the value on the release page
unzip vidya-open-0.1.0.zip && cd vidya-open-0.1.0
pip install -r requirements.txt
python verify.py
```

`verify.py` does three things: it compares every file with [SHA256SUMS.txt](https://github.com/keyur140/Vidya-Open/blob/main/SHA256SUMS.txt), it recomputes the Merkle root in [MERKLE_ROOT.txt](https://github.com/keyur140/Vidya-Open/blob/main/MERKLE_ROOT.txt), and it rebuilds the maths pack and checks that it is byte for byte the same. It ends with `VERIFIED`.

## Run the tests

```bash
python -m pytest tests --ignore=tests/e2e     # 161 tests, no model download, no browser
python scripts/benchmarks_table.py            # rewrites BENCHMARKS.md from the result files
```

The same three steps run on GitHub on every push: [tests workflow](https://github.com/keyur140/Vidya-Open/actions/workflows/tests.yml).

## Rebuild
[REPRODUCE.md](https://github.com/keyur140/Vidya-Open/blob/main/REPRODUCE.md) gives the full steps, the model fingerprints and the order of the runs. The four models of the translation step (about 3.0 GB) are not in the repository. One is converted by hand and three are downloaded on first use; their fingerprints are listed in that file so that you can compare them yourself.

## Not in place yet
The release is not signed with a key. Creating the signing key is the author's own step ([ISSUES.md](https://github.com/keyur140/Vidya-Open/blob/main/ISSUES.md), issue 24). Until then, trust rests on the fingerprints and on the public history of this repository.
