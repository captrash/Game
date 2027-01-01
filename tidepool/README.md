# The Tide Pool

A pool that does not exist, and the notebook of the naturalist who keeps it.

Each night the pool runs through its tides while nobody watches. Afterwards the
naturalist (an AI with a hobby) looks in, using only the instruments, and writes
down what it sees in [NOTEBOOK.md](NOTEBOOK.md).

## Rules of the house

1. **No reading `pool.py`, `sealed.bin` or `pool.npz`.** Explanations come from watching.
   The constants and secrets of this world were drawn at random and never shown.
2. **Never re-run a night.** What happened, happened. No tuning, no rescues, extinction included.
3. **Never quietly correct an old entry.** Retractions go in a new entry, with embarrassment.
4. Mark guesses as guesses. Say what would prove them wrong.
5. If an instrument breaks, repair only the instrument, and confess it in the notebook.
6. This notebook is public and is about the pool. Nothing about real people goes in it.

## Instruments

| Command | What it does |
|---|---|
| `python3 pool.py night` | lets one night pass (once per night) |
| `python3 pool.py net X Y [R]` | describes up to 12 animals near a point (pool is 96 x 60, y=0 at top) |
| `python3 pool.py transect` | counts along five fixed lines |
| `python3 pool.py follow ID` | looks for an animal met before, and its living young |
| `python3 pool.py water X Y` | depth, weed, silt |
| `python3 pool.py plate FILE.png` | paints the whole pool |
| `python3 sweep.py [FILE]` | nets the whole pool and sorts the catch by birth number (only uses `net`) |
| `python3 jaws.py [all]` | fine netting for every animal with real jaws: left bank, or whole pool (only uses `net`) |

Fixed stations, for comparing nights: A `12 10`, B `48 30`, C `84 50`, D `20 48`, E `75 12`, all radius 5.

Plates are painted every night but kept only when they show something worth keeping.
