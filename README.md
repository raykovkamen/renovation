# Renovation: main room + bathroom

- `main-room-renovation.pdf`: the plan (Bulgarian, 12 pages). Start here.
- `main-room-renovation-EN.pdf`: the English copy of the PDF (11 pages).
- `3d-view/`: walk-around 3D. `room.html` and `bath.html` are the two rooms; `house.html` is the whole house (both floors; rooms other than these two are grey placeholders, sized from the not-to-scale plans). Open them in a browser (download or clone the repo first; GitHub does not run them in the page view). Both room viewers have an **Options** (Варианти) panel: 283 alternatives for the main room and 170 for the bathroom, from Bulgarian shops, in four styles (modern dark, minimal light, cozy warm, sauna/spa) and three price levels. They are stored in `source-files/alternatives.json`, with photos in `source-files/photos/alt/` (`*_t.jpg` = flat texture photos). Each option changes the 3D model's shape, colour or real surface photo, and a running total updates. 12 presets (style × budget / mid / premium) set a whole room in one click. The current picks stay the default.
- `source-files/`: the pages behind the PDF and the scripts to rebuild it (see its README).
- `1000*.jpg` / `.png`: the original photos and sketches of the rooms.
