# Handoff: JLCPCB panel BOM (mouse ×5 + HD800 ×1 + dongle ×6)

Paste everything below the line into a new Claude Code session started in
`C:\Users\aarni\Documents\CAD\HD800\HD800-wireless`.

---

Continue building a per-panel JLCPCB BOM, and a matching CPL, for an Altium panel. The earlier session did the data gathering. It could not query LCSC because the Bowmark LCSC MCP had no API key at the time. The key is fixed now. Use `mcp__bowmark-lcsc__search` and `mcp__bowmark-lcsc__product` (load them with ToolSearch first). If they still fail, use the in-app browser on `https://jlcpcb.com/partdetail/<Cxxxx>` and LCSC search pages (`https://www.lcsc.com/search?q=<MPN>`). Both pages are readable with get_page_text. Do not curl LCSC or JLC APIs: the permission classifier blocks it.

## User's rules (from the original request)
- Panel (Altium `C:\Users\Public\Documents\Altium\mouse panel\panel.PcbDoc`) = 5× mouse, 1× HD800 headphone DAC/amp, 6× dongle, placed as embedded board arrays.
- Sources:
  - Mouse: `C:\Users\Public\Documents\Altium\Mouse PCB V2\Mouse PCB V2.PrjPcb`, ActiveBOM `reshaped_pcb.BomDoc`, board in the panel = `reshaped cursed pcb.PcbDoc`.
  - Dongle: `C:\Users\Public\Documents\Altium\dongle\dongle.PrjPcb`, ActiveBOM `dongle.BomDoc`.
  - HD800: the KiCad project in this folder.
- Passives usually have only a value. Always overspec: resistors 1% or better, capacitors 10 V or more unless that really raises the cost (0201 high-value MLCCs may only exist at 6.3 V; flag those).
- Power inductors: the DFE201210U series.
- Minimize BOM line count: each extra line costs about 1.5 €. Reuse the same part across boards wherever value and footprint match. JLC Basic / Preferred Extended parts avoid the loading fee, so prefer them.
- Everything should be in stock except the mouse sensor PAW3395 (U3), which the user sources separately. Leave it out of the JLC BOM and list it separately.
- LCSC numbers in the mouse ActiveBOM are trusted starting points. Verify their stock.
- Deliverable: a per-panel BOM in JLC format (`Comment, Designator, Footprint, LCSC Part #`), quantities for the whole panel.

## Files already prepared (in `panel-bom-work/`)
- `schparse.py`: offline Altium SchDoc parser (olefile). Run it with `python -I -X utf8 schparse.py <SchDoc...> > out.json`. Component kind comes from `COMPONENTKINDVERSION2` (5 = Standard No BOM).
- `mouse_sch.json`, `dongle_sch.json`: parsed parameters (Value etc.) per sheet. Mouse_Click.SchDoc is instantiated 3× (designator suffix `_M1.._M3`).
- `hd800_bom.csv`: KiCad BOM grouped by Value/Footprint/Voltage, made with kicad-cli 10 (`C:\Program Files\KiCad\10.0\bin\kicad-cli.exe`). There are no DNPs and no MPN fields. The `Note` column holds `Design_note`.
- `hd800_pos.csv`: KiCad placement file, 121 parts.
- `panel_pick_place_altium.txt`: the Altium P&P generated from panel.PcbDoc, 1,021 rows, units in mil. It includes No-BOM test pads and fiducials.

## Key findings so far
1. **Designators collide across the panel.** Altium's panel P&P uses raw designators (C1 appears 12×, from three different boards). JLC matches BOM to CPL by designator, so:
   - Rename every placement to `M1-..M5-`, `D1-..D6-`, `H-` prefixes, e.g. `M3-C1`.
   - Classify each row by board type using footprint + comment + designator. HD800 uses KiCad footprint names (`C_0402_1005Metric`), mouse and dongle use Altium names. Mouse vs dongle share some (ANT1, X1, J2 USB4105).
   - Assign each row to an instance by spatial clustering. Seed with unique anchors (mouse U4 nRF54LM20A, dongle U2 AW37030, HD800 U1 AQFN-94), then iterate centroids with one-to-one assignment per designator.
   - Write a JLC CPL (`Designator, Mid X, Mid Y, Layer, Rotation`, in mm) containing only BOM rows, and a BOM whose Designator cells use the same prefixed names.
   - Embedded arrays: mouse 1×3 + 1×2, dongle 2×3, HD800 1×1.
2. **The HD800 board in the panel is stale.** The panel embeds `Imported (2) HD800-wireless\HD800-wireless.PcbDoc` (imported 12:55). The KiCad board (12:58) differs: the import has C10, C12 and C39, which no longer exist in KiCad. The user should re-import before ordering. These three must not get BOM lines.
3. **Dongle D1 (PRTR5V0U2X) looks wired reversed.** Pin 1 (GND per the Nexperia SOT143B pinout) goes to USB_5V and pin 4 (VCC) goes to GND. The mouse D1 is correct. If the footprint pads follow the datasheet, this forward-biases the clamp across VBUS. Verify against the datasheet and flag it prominently to the user.
4. **Dongle C10 (series element RF4–RF3 between the matching network and the antenna) is "Standard (No BOM)" with no value.** At the same position the mouse fits RF0R = 0 Ω 0201. Without it the dongle antenna is probably disconnected. Recommend fitting 0 Ω 0201: this adds no BOM line because RF0R already needs it. Ask the user.
5. HD800 value/note mismatches to flag: L1, L2 have value `DFE201210U-1R0M` but the note says `2.2uH DFE201210U-2R2M=P2`; R2/R5/R17 are 510k but the note says 100k; R13 is 232k but the note says 200k. Use the Value field and flag. If L1/L2 can be 2R2, that merges with mouse L1 (DFE201210U-2R2M=P2) and saves a line: ask.
6. Mouse 4.7 µH: L2 is 0603 (INDC1608). Dongle 4.7 µH: L1 is 0402 (INDC1005). Different packages, so two lines.
7. No-BOM items to exclude: all TP* on mouse and dongle; mouse C32, C33; dongle C10, C13, C14 (but see point 4). PCB-only HD800 footprints with no schematic BOM entry: TP1–TP4, J5 (TC2050).

## LCSC numbers from the mouse ActiveBOM (verify stock)
X1 Q22FA12800025 C187794 (confirmed in stock 12,520, Extended) · J1 BM02B-SURS-TF C385130 · D1 PRTR5V0U2X,215 C12333 · J2 USB4105-GF-A C2927038 · 100nF 0402 C1525 · 10nF 0402 C60133 · ANT 2450AT07A0100T C17531353 · BLM18PG121SN1D C14709 · C31 33uF 0805 C432920 · nRF54LM20A-PAAA C52078754 · X2 32.768k 2012 C5271168 · XL-Z1415RGBA-SG C22461783 · scroll encoder C398938 · D2F-01F-T C403989 · K3-1293S-E2 C145852 · PAW3395 = external.
Also found: 10uF 0402 10V X5R Samsung CL05A106MP5NUNC = C315248 (383k stock, Extended).

## Merged part needs (panel quantities = mouse×5, dongle×6, HD800×1)
Resistors 0201: 1M (mouse R8,R9,R12,R13,R20,R23–R25) 40 · 10k (R5) 5 · 47k (R6) 5 · 4.7k (R17,R18) 10 · 200Ω (mouse R10, dongle R2) 11 · 2.2Ω short-0201 (mouse R7, dongle R1) 11 · 5.1k (dongle R3,R4) 12 · 0Ω RF-0201 (mouse RF0R) 5 (+6 if dongle C10 is fitted).
Resistors 0402: 1M (mouse R1/R2_M1–M3, R3, R4, R11, R16, R19, R22 = 12/board; HD800 R9, R18, R19) 63 · 470Ω (mouse R14, R31) 10 · 330Ω (R15, R21, R27, R28) 20 · HD800 only: 5.1k ×2, 510k ×3, 100k ×6, 2k ×1, 10k ×8, 0R ×2, 232k ×1, 560R ×1, 22R ×4, 2R ×2.
Caps 0201: 100nF (mouse C3,C4,C5,C20,C35; dongle C2–C4) 43 · 4.7uF (mouse C1,C11; dongle C5,C7) 22 (C11/C7 sit on 5 V VBUS, so the rating matters) · 2.2uF (mouse C8,C12; dongle C6,C8) 22 · 1pF (mouse C6, dongle C9) 11 · 1.2pF RF (mouse C9, dongle C11) 11 · 1.5pF RF (mouse C10, dongle C12) 11. Use C0G / high-Q for the pF parts.
Caps 0402: 100nF (mouse C7,C25,C27,C22,C24; dongle C16,C18; HD800 21) 58 → C1525 · 10uF (mouse C2,C13,C14,C17,C19,C23,C28; dongle C1,C17) 47 → C315248 · 4.7uF (mouse C26) 5 · 2.2uF (mouse C18,C29; HD800 14) 24 · 1uF (mouse C15,C16; dongle C19,C20; HD800 10) 32 · 100pF (mouse C30/C34_M1–M3, C36–C39) 50 · 10nF (mouse C21, dongle C15) 11 → C60133 · HD800 only: 1nF ×2, 2.2nF ×1, 0.7pF C0G ×1.
Caps 0603 (HD800): 10uF ×5, 22uF ×1, 4.7uF ×3, 15uF ×4 (if 15uF/10V is scarce, suggest 22uF to merge with C13; ask, do not change). Cap 0805: 33uF (mouse C31) 5 → C432920.
Inductors: DFE201210U-2R2M=P2 (mouse L1) 5 · DFE201210U-1R0M (HD800 L1,L2) 2 · 4.7uH 0603 (mouse L2) 5 · 4.7uH 0402 (dongle L1) 6 · 0201 RF: 1nH 11, 3.6nH 11, 4.7nH 11, 3.3nH 11 (mouse L6/L4/L7/L8, dongle L2/L3/L4/L5) · ferrite 0201 120Ω@100MHz 200mA 500mΩ (mouse FB5, dongle FB1) 11 · BLM18PG121SN1D (mouse FB1–4, dongle FB2–5) 44 · HD800: 2.2nH 0402 ×1, 10uH 0603 80mA ×2.
Actives / mechanical: nRF54LM20A-PAAA 11 · 32MHz 2016 8pF crystal (mouse X1, dongle X1, HD800 Y1) 12 → C187794 · 32.768k (mouse X2) 5 · 2450AT07A0100T (mouse, dongle, HD800 AE1) 12 · USB4105-GF-A (mouse J2, dongle J2, HD800 J1) 12 · PRTR5V0U2X 11 · AW37030D330DNR (dongle U2; the library description says 1.8 V but the MPN suggests 3.3 V, so check) 6 · XL-Z1415RGBA-SG 15 · PMX100UN (Q3–Q8) 30 · nPM1300-CAAA 5 · BM02B-SURS-TF 5 · FH34SRJ-6S-0.5SH(50) 5 · D2F-01F-T 15 · K3-1293S-E2 10 · scroll encoder 5 · HD800: USBLC6-2SC6, RHTVSBC0321-T, JST S3B-PH-K (J2), nRF5340-QKAA, CS43131-CNZR ×2, ETA6003Q3Q, SC7A20, TLV62568DBVR, RT9080-18GJ5.

## Remaining steps
1. Look up every line on LCSC/JLC. Prefer Basic parts, check stock ≥ panel qty + attrition, apply the overspec rules, and record the LCSC #, MPN, voltage/tolerance, Basic/Extended status and unit price.
2. Build the prefixed CPL from `panel_pick_place_altium.txt` (after the user re-imports the HD800 board, regenerate it: File › Assembly Outputs › Generates pick and place files on panel.PcbDoc) and the matching JLC BOM, as CSV and/or XLSX.
3. Write a short report covering line count, estimated cost, Extended-part count, items for the user to decide (findings 2–5), and PAW3395 as consigned/excluded.
