# Dawn's Bocce Club

A bocce game for the browser. Play it at **https://dawns-bocce-club.vercel.app**

- **Learn:** 12 short drills, with a star for each
- **Match:** play Coral at three levels, or two players on one device, on four courts
- **Score quiz:** practice counting the points
- **Daily 5:** five accuracy shots a day

Slide sideways to step along the release line, pull back to aim and set power, then let go.
On a keyboard, use A and D to step, the arrow keys to aim and set power, and Enter to roll.

## Run it

Open `index.html` in a browser. The whole game is in that one file.

## Change it

`index.html` is generated. Edit the files in `src/`, then run:

```
python src/build.py
```

The build starts from `original.html`, the first version of the game, and applies the changes in `src/`.

Pushing to `main` updates the live game automatically.
