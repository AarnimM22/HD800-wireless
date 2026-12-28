# Panel BOM for JLC: 5× mouse + 6× dongle

The HD800 has been dropped from the panel (it cost more than the setup/loading fees it saved, and CS43131 stock fell to 4). `build_panel.py` skips it while `INCLUDE_HD800 = False`; its part choices stay in `parts.py`.

Generated 2026-11-29 (panel saved 15:13) by `build_panel.py` (part choices in `parts.py`).

- **panel_jlc_bom.csv**: JLC BOM (`Comment, Designator, Footprint, LCSC Part #`, plus Quantity/MPN/Notes). Quantities are for the whole panel.
- **panel_jlc_cpl.csv**: JLC CPL in mm, 768 placements. Designators are prefixed `M1-…M5-` and `D1-…D6-` to match the BOM.
- **panel_build_log.txt**: per-line counts, overrides, and every excluded placement with the reason.

To rebuild, save the panel, mouse and dongle PCBs in Altium, then run:

1. `python -X utf8 make_pick_place.py` computes `panel_pick_place_computed.txt` from the saved PCB files. It reproduces all 893 mouse/dongle rows of Altium's 28 Nov export to within 0.0007 mil.
2. `python -I -X utf8 build_panel.py` builds the BOM and CPL. To use a real Altium export instead, skip step 1 and pass its path here.

Schematic values come from `mouse_sch.json` and `dongle_sch.json`. They matched the saved schematics on 29 Nov. If the schematics change, refresh them with `schparse.py`.

## Summary

| | |
|---|---|
| BOM lines | **48** (≈ 72 € line fees at 1.5 €/line) |
| Placements | 768 per panel, including 1 THT line (D2F ×15) |
| Stock | Every line is in stock at JLC/LCSC for the panel quantity |
| Antenna | C17531353 ×11 per panel (55 for 5 panels), taken from your JLC private stock (70 pcs) |
| Excluded | PAW3955 (mouse U3 ×5, you source it); scroll encoder (mouse EN1 ×5, hand-soldered); test pads; No-BOM C32/C33 (mouse) and C13/C14 (dongle) |

## Changes applied (your decisions)

- **USB ferrites:** ground and shell are now 0 Ω 0603 (C21189, 33 pcs): mouse FB1–FB3, dongle FB3–FB5. The VBUS ferrites stay (C14709, 11 pcs): mouse FB4, dongle FB2. The numbering differs between the boards. The 0201 DECD–DECA ferrites (mouse FB5, dongle FB1) are unchanged. These are overrides in `parts.py`; the schematics still list ferrites.
- **Scroll encoder (mouse EN1)** is left out of the BOM and CPL. It will be soldered by hand.
- **Dongle C10** is now 0 Ω 0201 on the existing 0R line (C270337, 11 pcs total). This is done as an override in `parts.py`; the dongle schematic still has C10 as No-BOM.
- **HD800 C49/C50/C61/C62** changed from 15 µF to 22 µF 10 V (C86295), merged with C13.
- **HD800 L1/L2** changed to DFE201210U-2R2M=P2 (C2049745), merged with mouse L1. The KiCad Value field still says 1R0, so update it there.
- **USB-C** uses the DEALON clone USB-TYPE-C-018 (C2927038) on all 12 boards.
- **Dongle U2** is now AW37030D180DNR (1.8 V, C5125893, 3,530 in stock, same DFN1x1-4L package). The dongle schematic/ActiveBOM still names the D330 (3.3 V) version, so update it there too.
- **Dongle L1** now uses the same part as mouse L2: TDK MLZ1608M4R7WT000 (C76799, 4.7 µH 0603, 120 mA, 0.5 Ω). This matches Nordic's reference L1 (4.7 µH 0603, 120 mA, 0.65 Ω). The dongle footprint is now 0603.
- **RF matching (mouse + dongle)** now matches the nRF54LM20A-PAAA reference BOM: Murata LQP03HQ high-Q inductors for 3.3/3.6/4.7 nH, LQP03TN for 1.0 nH, and GJM high-Q C0G with ±0.05 pF for 1.2/1.5 pF.
- Confirmed as is: D2F-01F (C403989), SC7A20HTR, HD800 R2/R5/R17 = 510k and R13 = 232k.

## Before ordering

1. Check the antenna, bottom LEDs (M-D2/D3), USB-C and PRTR5V0U2X in JLC's placement preview. Dongle D1 is fixed in the saved PCB (pin 1 = GND, pin 4 = USB_5V; its rotation did not change), and L1 has its 0603 footprint.
2. Update the source schematics so they match this BOM: dongle U2 → AW37030D180DNR; dongle C10 → 0 Ω fitted.
3. Mouse X2 (C5271168) is a 6 pF 32.768 kHz crystal; Nordic's reference uses 9 pF. The nRF54L LFXO has internal load caps, so set the load capacitance in firmware to match 6 pF.

## Low-stock lines (order soon)

Stock was checked on 28 Nov. Quantities needed are per panel.

XL-Z1415RGBA-SG C22461783: 155, need 15 · 32.768 kHz C5271168: 270, need 5 · nPM1300 C25346894: 199 at JLC, need 5

## Notes

- **HD800 placement vs KiCad.** The panel copy is the KiCad board rotated 180°. Footprint origins match KiCad except AE1, J1, J2 (0.8–2 mm) and C33/R31 (≈0.1 mm). This is a coordinate convention, not moved parts: Altium's P&P "Center" is the centre of the footprint's bounding box, while KiCad's .pos uses the footprint origin. On J2 (JST PH, origin at pin 1) the 2.0 mm gap is exactly one pin pitch to the middle pin. The CPL uses Altium's centres, which is what JLC expects.
- **CPL rotations** are converted from Altium in `jlc_rot()`:
  - Bottom side: JLC = 180 − Altium + fix. Top side: JLC = Altium + fix. Altium mirrors bottom parts top-to-bottom (confirmed from the LED pads on D2/D3/D4). JLC's bottom angle convention is not confirmed by JLC; the rule matches what its preview showed (passives negated, USB-C 180° out).
  - Fixes (`ROT_FIX`): PRTR5V0U2X +180, LED +90, BM02B battery connector +180, K3 side switches +90.
  - Antenna: **mouse −90, dongle +90**, because the RF pads are at opposite ends of the two footprints. JLC's marked end goes on the RF pads, as in the preview of the earlier working mouse (checked against the old PCB file).
- Overspec was applied where a better part exists at similar cost: all resistors 1%, caps mostly ≥ 10 V.
