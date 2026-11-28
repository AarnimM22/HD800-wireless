# Panel BOM for JLC: 5× mouse + 6× dongle + 1× HD800

Generated 2026-11-28 by `build_panel.py` (part choices in `parts.py`).

- **panel_jlc_bom.csv**: JLC BOM (`Comment, Designator, Footprint, LCSC Part #`, plus Quantity/MPN/Notes). Quantities are for the whole panel.
- **panel_jlc_cpl.csv**: JLC CPL in mm, 886 placements. Designators are prefixed `M1-…M5-`, `D1-…D6-`, `H-` to match the BOM.
- **panel_build_log.txt**: per-line counts, overrides, and every excluded placement with the reason.

To rebuild after a new P&P export: `python -I -X utf8 build_panel.py "<new pick place.txt>"`

## Summary

| | |
|---|---|
| BOM lines | **75** (≈ 113 € line fees at 1.5 €/line) |
| Placements | 886, including 3 THT lines (D2F ×15, encoder ×5, S3B ×1) |
| Component cost | ≈ $150 before JLC attrition and minimum quantities. nRF54LM20A ×11 alone is $69 |
| Stock | Every line is in stock at JLC/LCSC for the panel quantity |
| Antenna | C17531353 ×12, taken from your JLC private stock (70 pcs) |
| Excluded | PAW3395 (mouse U3 ×5, you source it); test pads; No-BOM C32/C33 (mouse) and C13/C14 (dongle); HD800 TP1–7, J5, and C10/C12/C39 (DNP in KiCad; the Altium import drops the DNP flag) |

## Changes applied (your decisions)

- **Dongle C10** is now 0 Ω 0201 on the existing 0R line (C270337, 11 pcs total). This is done as an override in `parts.py`; the dongle schematic still has C10 as No-BOM.
- **HD800 C49/C50/C61/C62** changed from 15 µF to 22 µF 10 V (C86295), merged with C13.
- **HD800 L1/L2** changed to DFE201210U-2R2M=P2 (C2049745), merged with mouse L1. The KiCad Value field still says 1R0, so update it there.
- **USB-C** uses the DEALON clone USB-TYPE-C-018 (C2927038) on all 12 boards.
- **Dongle U2** is now AW37030D180DNR (1.8 V, C5125893, 3,530 in stock, same DFN1x1-4L package). The dongle schematic/ActiveBOM still names the D330 (3.3 V) version, so update it there too.
- **Dongle L1** now uses the same part as mouse L2: TDK MLZ1608M4R7WT000 (C76799, 4.7 µH 0603, 120 mA, 0.5 Ω). This matches Nordic's reference L1 (4.7 µH 0603, 120 mA, 0.65 Ω). **The dongle footprint is still 0402 (INDC1005X04L) and must be changed to 0603.**
- **RF matching (mouse + dongle)** now matches the nRF54LM20A-PAAA reference BOM: Murata LQP03HQ high-Q inductors for 3.3/3.6/4.7 nH, LQP03TN for 1.0 nH, and GJM high-Q C0G with ±0.05 pF for 1.2/1.5 pF.
- Confirmed as is: D2F-01F (C403989), SC7A20HTR, HD800 R2/R5/R17 = 510k and R13 = 232k.

## Before ordering

1. Dongle D1 was reversed and is fixed in the dongle design; the dongle L1 footprint still needs changing to 0603. After both, update the dongle in the panel, regenerate the panel P&P and re-run `build_panel.py` so the CPL has the new positions and rotations.
2. Update the source schematics so they match this BOM: HD800 L1/L2 → 2R2 and C49/C50/C61/C62 → 22 µF; dongle U2 → AW37030D180DNR; dongle C10 → 0 Ω fitted.
3. Mouse X2 (C5271168) is a 6 pF 32.768 kHz crystal; Nordic's reference uses 9 pF. The nRF54L LFXO has internal load caps, so set the load capacitance in firmware to match 6 pF.

## Low-stock lines (order soon)

CS43131-CNZR C965907: **14** in stock, need 2 · XL-Z1415RGBA-SG C22461783: 155, need 15 · 32.768 kHz C5271168: 270, need 5 · nPM1300 C25346894: 199 at JLC, need 5

## Notes

- **HD800 placement vs KiCad.** The panel copy is the KiCad board rotated 180°. Footprint origins match KiCad except AE1, J1, J2 (0.8–2 mm) and C33/R31 (≈0.1 mm). This is a coordinate convention, not moved parts: Altium's P&P "Center" is the centre of the footprint's bounding box, while KiCad's .pos uses the footprint origin. On J2 (JST PH, origin at pin 1) the 2.0 mm gap is exactly one pin pitch to the middle pin. The CPL uses Altium's centres, which is what JLC expects.
- CPL rotations are Altium's raw values. Check them in JLC's placement preview, especially the WLCSPs, SOT-143B, LEDs and the USB-C.
- Overspec was applied where a better part exists at similar cost: all resistors 1%, caps mostly ≥ 10 V.
