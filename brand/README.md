# Brand

`build.py` draws the header of this profile, the cards and the header of each repository, in a light and a dark version. Gray is what came before, amber is what the project achieved. The numbers come from the repositories themselves; the files in `data/` are copies of their results.

```bash
pip install pillow
python brand/build.py images profile card-inmet-lakehouse   # needs Google Chrome
```
