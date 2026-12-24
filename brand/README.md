# Brand

`build.py` draws the header of this profile, the stack and the header of each repository, in a light and a dark version. Gray is what came before, amber is what the project achieved. The numbers come from the repositories themselves; the files in `data/` are copies of their results.

```bash
pip install pillow
python brand/build.py images profile         # needs Google Chrome
python brand/build.py images/stack stack
```

The logos in `icons/` come from [Simple Icons](https://simpleicons.org) (CC0).
