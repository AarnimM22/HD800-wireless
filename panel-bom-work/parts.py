"""Part selection for the panel BOM. Stock checked 2026-11-28 (LCSC via Bowmark, JLC part pages)."""
import re

_rows = [
    # key, comment, footprint, lcsc, mpn, note
    # ---- resistors 0201 (all 1%)
    ('R:1m:0201', '1M 1% 0201', '0201', 'C473482', '0201WMF1004TEE', ''),
    ('R:10k:0201', '10k 1% 0201', '0201', 'C473048', '0201WMF1002TEE', ''),
    ('R:47k:0201', '47k 1% 0201', '0201', 'C270345', '0201WMF4702TEE', ''),
    ('R:4.7k:0201', '4.7k 1% 0201', '0201', 'C270346', '0201WMF4701TEE', ''),
    ('R:200:0201', '200R 1% 0201', '0201', 'C270359', '0201WMF2000TEE', ''),
    ('R:2.2:0201', '2.2R 1% 0201', '0201', 'C473517', '0201WMF220KTEE', 'JLC stock 4,136'),
    ('R:5.1k:0201', '5.1k 1% 0201', '0201', 'C270344', '0201WMF5101TEE', ''),
    ('R:0:0201', '0R 0201', '0201', 'C270337', '0201WMJ0000TEE', ''),
    # ---- resistors 0603
    ('R:0:0603', '0R 0603', '0603', 'C21189', '0603WAF0000T5E', 'Replaces the USB ground and shell ferrites; VBUS keeps its ferrite'),
    # ---- resistors 0402 (all 1%)
    ('R:1m:0402', '1M 1% 0402', '0402', 'C26083', '0402WGF1004TCE', ''),
    ('R:470:0402', '470R 1% 0402', '0402', 'C25117', '0402WGF4700TCE', ''),
    ('R:330:0402', '330R 1% 0402', '0402', 'C25104', '0402WGF3300TCE', ''),
    ('R:5.1k:0402', '5.1k 1% 0402', '0402', 'C25905', '0402WGF5101TCE', ''),
    ('R:510k:0402', '510k 1% 0402', '0402', 'C11616', '0402WGF5103TCE', 'HD800 R2/R5/R17: note says 100k, value 510k used'),
    ('R:100k:0402', '100k 1% 0402', '0402', 'C25741', '0402WGF1003TCE', ''),
    ('R:2k:0402', '2k 1% 0402', '0402', 'C4109', '0402WGF2001TCE', ''),
    ('R:10k:0402', '10k 1% 0402', '0402', 'C25744', '0402WGF1002TCE', ''),
    ('R:0:0402', '0R 0402', '0402', 'C17168', '0402WGF0000TCE', ''),
    ('R:232k:0402', '232k 1% 0402', '0402', 'C27000', '0402WGF2323TCE', 'HD800 R13: note says 200k, value 232k used'),
    ('R:560:0402', '560R 1% 0402', '0402', 'C25126', '0402WGF5600TCE', ''),
    ('R:22:0402', '22R 1% 0402', '0402', 'C25092', '0402WGF220JTCE', ''),
    ('R:2:0402', '2R 1% 0402', '0402', 'C270630', '0402WGF200KTCE', ''),
    # ---- capacitors 0201
    ('C:100nf:0201', '100nF 10V X5R 0201', '0201', 'C76934', 'GRM033R61A104KE15D', ''),
    ('C:4.7uf:0201', '4.7uF 6.3V X5R 0201', '0201', 'C2880368', 'JDK063BBJ475MV-AT', 'No 10V 0201 4.7uF exists; mouse C11 / dongle C7 sit on 5V VBUS'),
    ('C:2.2uf:0201', '2.2uF 10V X5R 0201', '0201', 'C319184', 'GRM033R61A225ME47D', ''),
    ('C:1pf:0201', '1pF C0G 25V 0201 high-Q', '0201', 'C91603', 'GJM0335C1E1R0BB01D', 'Nordic ref C8: 1.0pF C0G 25V'),
    ('C:1.2pf:0201', '1.2pF C0G 50V ±0.05pF 0201 high-Q', '0201', 'C1864231', 'GJM0335C1H1R2WB01D', 'Nordic ref C3: NP0 50V ±0.05pF'),
    ('C:1.5pf:0201', '1.5pF C0G 25V ±0.05pF 0201 high-Q', '0201', 'C435397', 'GJM0335C1E1R5WB01D', 'Nordic ref C12: NP0 ±0.05pF 25V high-Q'),
    # ---- capacitors 0402
    ('C:100nf:0402', '100nF 16V X7R 0402', '0402', 'C1525', 'CL05B104KO5NNNC', ''),
    ('C:10uf:0402', '10uF 10V X5R 0402', '0402', 'C315248', 'CL05A106MP5NUNC', ''),
    ('C:4.7uf:0402', '4.7uF 10V X5R 0402', '0402', 'C23733', 'CL05A475MP5NRNC', ''),
    ('C:2.2uf:0402', '2.2uF 10V X5R 0402', '0402', 'C107369', 'CL05A225KP5NSNC', ''),
    ('C:1uf:0402', '1uF 25V X5R 0402', '0402', 'C52923', 'CL05A105KA5NQNC', ''),
    ('C:100pf:0402', '100pF 50V C0G 0402', '0402', 'C1546', '0402CG101J500NT', ''),
    ('C:10nf:0402', '10nF 50V X7R 0402', '0402', 'C60133', 'CC0402KRX7R9BB103', ''),
    ('C:1nf:0402', '1nF 50V X7R 0402', '0402', 'C1523', '0402B102K500NT', ''),
    ('C:2.2nf:0402', '2.2nF 50V X7R 0402', '0402', 'C1531', '0402B222K500NT', ''),
    ('C:0.7pf:0402', '0.7pF C0G 50V 0402 high-Q', '0402', 'C161349', 'GJM1555C1HR70BB01D', ''),
    # ---- capacitors 0603 / 0805
    ('C:10uf:0603', '10uF 10V X5R 0603', '0603', 'C19702', 'CL10A106KP8NNNC', ''),
    ('C:22uf:0603', '22uF 10V X5R 0603', '0603', 'C86295', 'CL10A226MP8NUNE', 'HD800 C49/C50/C61/C62 changed from 15uF'),
    ('C:4.7uf:0603', '4.7uF 10V X5R 0603', '0603', 'C1705', 'CL10A475KP8NNNC', ''),
    ('C:33uf:0805', '33uF 10V X5R 0805', '0805', 'C342635', 'C2012X5R1A336MTJ00E', '10V instead of ActiveBOM 6.3V C432920'),
    # ---- inductors / beads
    ('DFE2R2', '2.2uH DFE201210U-2R2M=P2', '0805', 'C2049745', 'DFE201210U-2R2M=P2', 'HD800 L1/L2 changed from 1R0 to 2R2 (per design note)'),
    ('L:4.7uh:0603', '4.7uH 0603 120mA MLZ1608', '0603', 'C76799', 'MLZ1608M4R7WT000', 'Nordic ref L1: 4.7uH 0603 120mA 0.65ohm'),
    ('L:10uh:0603', '10uH 0603 90mA', '0603', 'C76798', 'MLZ1608M100WT000', ''),
    ('L:1nh:0201', '1.0nH 0201 RF 750mA', '0201', 'C98039', 'LQP03TN1N0B02D', 'Nordic ref L5: 750mA ±0.2nH'),
    ('L:3.3nh:0201', '3.3nH 0201 RF high-Q ±0.1nH', '0201', 'C237380', 'LQP03HQ3N3B02D', 'Nordic ref L4: 500mA ±0.1nH 170mohm'),
    ('L:3.6nh:0201', '3.6nH 0201 RF high-Q ±0.1nH', '0201', 'C237447', 'LQP03HQ3N6B02D', 'Nordic ref L2: 500mA ±0.1nH 170mohm'),
    ('L:4.7nh:0201', '4.7nH 0201 RF high-Q ±3%', '0201', 'C237443', 'LQP03HQ4N7H02D', 'Nordic ref L3: ±3% 250mohm'),
    ('L:2.2nh:0402', '2.2nH 0402 RF', '0402', 'C86061', 'LQG15HS2N2S02D', ''),
    ('FB0201', 'Ferrite 120R@100MHz 0201', '0201', 'C83991', 'BLM03AX121SN1D', ''),
    ('BLM18', 'Ferrite 120R@100MHz 0603', '0603', 'C14709', 'BLM18PG121SN1D', ''),
    # ---- semis / RF / timing
    ('NRF54LM20A', 'nRF54LM20A-PAAA', 'WLCSP/BGA98', 'C52031439', 'NRF54LM20A-PAAA-R7', ''),
    ('NRF5340', 'nRF5340-QKAA', 'AQFN-94', 'C3606967', 'NRF5340-QKAA-R7', ''),
    ('NPM1300', 'nPM1300-CAAA', 'WLCSP-35', 'C25346894', 'NPM1300-CAAA-R7', ''),
    ('CS43131', 'CS43131-CNZR', 'QFN-40', 'C965907', 'CS43131-CNZR', 'JLC stock only 14'),
    ('ETA6003', 'ETA6003Q3Q', 'QFN-16', 'C5455585', 'ETA6003Q3Q', ''),
    ('SC7A20', 'SC7A20HTR', 'LGA-12', 'C19274408', 'SC7A20HTR', ''),
    ('TLV62568', 'TLV62568DBVR', 'SOT-23-5', 'C163219', 'TLV62568DBVR', ''),
    ('RT9080', 'RT9080-18GJ5', 'TSOT-23-5', 'C426476', 'RT9080-18GJ5', ''),
    ('AW37030', 'AW37030D180DNR 1.8V LDO', 'DFN1x1-4', 'C5125893', 'AW37030D180DNR', 'Schematic MPN says D330 (3.3V); 1.8V per design intent'),
    ('PMX100UN', 'PMX100UN', 'DFN0603-3', 'C3288239', 'PMX100UNZ', ''),
    ('PRTR', 'PRTR5V0U2X', 'SOT-143B', 'C12333', 'PRTR5V0U2X,215', ''),
    ('USBLC6', 'USBLC6-2SC6', 'SOT-23-6', 'C7519', 'USBLC6-2SC6', ''),
    ('RHTVS', 'RHTVSBC0321-T', 'DFN0603-2', 'C5116457', 'RHTVSBC0321-T', ''),
    ('LED', 'XL-Z1415RGBA-SG', '1.6x1.5', 'C22461783', 'XL-Z1415RGBA-SG', 'JLC stock 155'),
    ('XTAL32M', '32MHz 8pF 10ppm 2016', 'SMD2016-4P', 'C187794', 'Q22FA12800025', ''),
    ('XTAL32K', '32.768kHz 6pF 2012', 'SMD2012-2P', 'C5271168', 'Q-SC20S0322060AAAF', 'JLC stock 270'),
    ('ANT', '2450AT07A0100T chip antenna', '2450AT07', 'C17531353', '2450AT07A0100001T', 'From own JLC private stock (70 pcs)'),
    # ---- connectors / mechanical
    ('USB4105', 'USB-C 16P (USB4105-GF-A compatible)', 'USB-C 16P', 'C2927038', 'USB-TYPE-C-018', 'DEALON clone of GCT USB4105-GF-A, per ActiveBOM'),
    ('BM02B', 'BM02B-SURS-TF', 'JST SUR 2P', 'C385130', 'BM02B-SURS-TF(LF)(SN)', ''),
    ('FH34', 'FH34SRJ-6S-0.5SH(50)', 'FPC 6P 0.5mm', 'C224194', 'FH34SRJ-6S-0.5SH(50)', ''),
    ('S3B', 'S3B-PH-K-S', 'JST PH 3P RA THT', 'C157929', 'S3B-PH-K-S(LF)(SN)', 'THT'),
    ('D2F', 'D2F-01F', 'THT', 'C403989', 'D2F-01F', 'THT'),
    ('K3', 'K3-1293S-E2', 'SMD slide', 'C145852', 'K3-1293S-E2', ''),
    ('ENC', 'EC10E1260502 scroll encoder', 'THT', 'C398938', 'EC10E1260502', 'THT'),
]
LINES = {k: dict(order=i, comment=c, footprint=fp, lcsc=l, mpn=m, note=n) for i, (k, c, fp, l, m, n) in enumerate(_rows)}

NAMED = [
    (r'2450AT07A0100', 'ANT'), (r'Q22FA12800025|32MHz', 'XTAL32M'), (r'Crystals & Oscillators', 'XTAL32K'),
    (r'USB4105', 'USB4105'), (r'PRTR5V0U2X', 'PRTR'), (r'AW37030', 'AW37030'), (r'XL-Z1415RGBA', 'LED'),
    (r'PMX100UN', 'PMX100UN'), (r'nPM1300', 'NPM1300'), (r'BM02B-SURS', 'BM02B'), (r'FH34SRJ', 'FH34'),
    (r'd2f-01F', 'D2F'), (r'K3-1293S', 'K3'), (r'Scroll_wheel_encoder', 'ENC'), (r'nRF54LM20A', 'NRF54LM20A'),
    (r'USBLC6', 'USBLC6'), (r'RHTVSBC0321', 'RHTVS'), (r'Conn_01x03_Pin', 'S3B'), (r'nRF5340', 'NRF5340'),
    (r'CS43131', 'CS43131'), (r'ETA6003', 'ETA6003'), (r'SC7A20', 'SC7A20'), (r'TLV62568', 'TLV62568'),
    (r'RT9080', 'RT9080'), (r'DFE201210U-2R2', 'DFE2R2'), (r'DFE201210U-1R0', 'DFE1R0'), (r'BLM18PG121', 'BLM18'),
]


def _val(value, comment):
    v = value if value and value != '*' else comment
    v = v.split(',')[-1] if v.startswith(('Capacitors,', 'Resistors,', 'Inductors,')) else v
    v = v.strip().split()[0].lower().replace('µ', 'u').replace('ohm', '')
    v = re.sub(r'^(\d+)k(\d)$', r'\1.\2k', v)      # 5k1 -> 5.1k
    v = re.sub(r'^(\d+(?:\.\d+)?)r$', r'\1', v)     # 560R -> 560
    return v


# Placements forced into the BOM regardless of schematic value / No-BOM kind
OVERRIDES = {
    ('D', 'C10'): 'R:0:0201',  # dongle antenna series element, fitted 0R like mouse RF0R
    ('H', 'L1'): 'DFE2R2',     # HD800 schematic value says 1R0; design note / intent is 2R2
    ('H', 'L2'): 'DFE2R2',
    ('D', 'L1'): 'L:4.7uh:0603',  # same part as mouse L2
    # USB ground and shell ferrites -> 0R. The VBUS ferrites stay (mouse FB4, dongle FB2).
    # The numbering differs between the boards.
    ('M', 'FB1'): 'R:0:0603',  # shell
    ('M', 'FB2'): 'R:0:0603',  # USB GND
    ('M', 'FB3'): 'R:0:0603',  # USB GND
    ('D', 'FB3'): 'R:0:0603',  # shell
    ('D', 'FB4'): 'R:0:0603',  # USB GND
    ('D', 'FB5'): 'R:0:0603',  # USB GND
}
REMAP = {
    'C:15uf:0603': 'C:22uf:0603',  # HD800 15uF -> 22uF/10V, merges with C13
}


def line_key(t, des, value, comment, pkg, fp):
    """Return a LINES key, or None to leave the placement out of the BOM."""
    if t == 'M' and des == 'U3':
        return None  # PAW3955 sourced by the user
    if t == 'M' and des == 'EN1':
        return None  # scroll encoder: not assembled at JLC, soldered by hand
    for text in (value, comment):  # Value wins over the note/comment
        for pat, key in NAMED:
            if text and re.search(pat, text, re.I):
                return key
    if des.startswith('FB'):
        return 'FB0201' if pkg == '0201' else 'BLM18'
    kind = des[0]
    if des.startswith('RF0R'):
        kind = 'R'
    if kind in 'RCL':
        k = f'{kind}:{_val(value, comment)}:{pkg}'
        return REMAP.get(k, k)
    return f'?{des}'
