# Clip-on case for a badminton swing sensor

A small case that clips onto a racket shaft and holds a motion-sensor board and a battery. The box is 36.8 x 21.4 x 12.1 mm and the whole thing weighs an estimated 12.5 g, so the racket still feels normal.

![The case clipped on a racket shaft](Pictures/On_racket_close.png)

**Why:** I play badminton. A swing sensor has to be light, stay put with sweaty hands and open for charging and repair. That makes the case and the clip the hard part, not the electronics.

**Status:** design only. Nothing has been printed or tested yet.

## What it has to do, and does it?
| Check | Result |
|---|---|
| Weight under 15 g | 12.5 g, of which 6.4 g is estimated or catalogue weight |
| Lid and latch bend without breaking | 2.1% strain against an assumed 2.4% limit: passes, but only just |
| Clip stays put in a hard swing (6 N) | Slide factor 6.4 and twist factor 2.2 with sweaty hands |
| Parts fit | No clashes in the 3D model, and the strap opens freely |

These are hand calculations with assumed friction, pad stiffness and plastic limits.

## The main decision: which clip?
| | Push-on C-clip | Hinged strap with latch |
|---|---|---|
| Twist factor, sweaty hands | 0.6, turns on the shaft | **2.2, holds** |
| Fitting it | Forces the arms open each time | Close and click |
| Parts | 1 | 2 and a steel pin |
| Decision | Rejected | **Chosen** |

Twisting is harder to stop than sliding, because the weight sits about 10 mm off the shaft. That decided it.

![Exploded view](Pictures/Exploded_view.png)

## What I would change next
- **A stronger sensor.** The board's motion sensor reads up to 16 g. A hard swing goes well past that, so a real product needs a high-g sensor and a new pocket for it.
- **More room in the snap-fits.** They pass by a small margin, so they need a print test first.

## Files
- `CAD/STEP/`: the assembly and every part. The CAD is built by a Python script from the sizes in `CAD/RacketSensorCase/design.py`, so a different shaft size means changing one number.
- `Drawing_base.pdf`: drawing of the base with tolerances
- `Engineering_workbook.xlsx`: weight table, snap-fit and clip checks, clip choice, costed parts list and a 5-unit build plan
- `source/`: the scripts for the CAD, pictures, drawing and checks
- `Pictures/`

## Credits
Racket sensors are not a new idea. Earlier student work: a [University of Virginia thesis](https://libraetd.lib.virginia.edu/public_view/oid-d7lsns8cvkqu26t509c0) and [Volante](https://devpost.com/software/volante). This case and clip are a new design.

Part data: [Seeed XIAO nRF52840 Sense](https://wiki.seeedstudio.com/XIAO_BLE/), [JXR401230 battery datasheet](https://www.melopero.com/wp-content/uploads/2023/12/401230.pdf), [Adafruit 100 mAh cell](https://www.adafruit.com/products/1570).
