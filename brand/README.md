# Brand

`profile.py` draws the images of the profile page: banner, contact buttons, projects and stack. `build.py` draws the header of each repository, in a light and a dark version. Gray is what came before, amber is what the project achieved.

```bash
pip install pillow                  # Google Chrome is also needed
python brand/profile.py images
python brand/build.py headers inmet-lakehouse
```

The files in `data/` are results of the repositories, except the state borders (Natural Earth, public domain). `stations_2024.json` has the average sunlight per day, in kWh/m², of the INMET stations with at least 80% of the days of 2024. `dinov2_nuclei_mask.png` is one answer of the segmentation API.

The logos come from [Devicon](https://devicon.dev) (MIT) and [Simple Icons](https://simpleicons.org) (CC0), and belong to their owners.
