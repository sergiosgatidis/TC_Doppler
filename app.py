import streamlit as st

st.set_page_config(page_title="TCD Vasospasm Report", layout="wide")

# Tighten vertical spacing globally
st.markdown("""
<style>
.compact-result { font-size: 0.85rem; margin: 4px 0 10px 0; }
.vessel-label { font-size: 0.9rem; font-weight: 600; margin: 8px 0 4px 0; }
</style>
""", unsafe_allow_html=True)

st.markdown("### Transcranial Doppler — Vasospasm / Emboli Report")

# ── helpers ────────────────────────────────────────────────────────────────

def calc(psv, edv):
    if psv is None or edv is None:
        return None, None, None
    mfv = (psv + 2 * edv) / 3
    ri  = (psv - edv) / psv if psv != 0 else None
    pi  = (psv - edv) / mfv if mfv != 0 else None
    return mfv, ri, pi


def mfv_label(mfv):
    if mfv is None: return "", "gray"
    if mfv < 120:   return "Normal", "green"
    if mfv < 150:   return "Mild vasospasm", "orange"
    if mfv < 200:   return "Moderate vasospasm", "orangered"
    return "Severe vasospasm", "red"


def pi_label(pi):
    if pi is None:  return "", "gray"
    if pi > 1.2:    return "↑ High resistance", "orange"
    return "Normal", "green"


def lr_label(lr):
    if lr is None:  return "", "gray"
    if lr < 3.0:    return "Normal", "green"
    if lr < 4.0:    return "Mild", "orange"
    if lr < 5.0:    return "Moderate", "orangered"
    if lr < 6.0:    return "Mod-severe", "red"
    return "Severe", "darkred"


def badge(text, color):
    return (f'<span style="background:{color};color:white;border-radius:3px;'
            f'padding:1px 5px;font-size:0.78rem;font-weight:600">{text}</span>')


def show_derived(container, mfv, ri, pi, lr=None):
    """Render one compact results line inside `container`."""
    parts = []
    if mfv is not None:
        lbl, col = mfv_label(mfv)
        parts.append(f"MFV <b>{mfv:.1f}</b> cm/s {badge(lbl, col)}")
    if ri is not None:
        parts.append(f"RI <b>{ri:.2f}</b>")
    if pi is not None:
        lbl, col = pi_label(pi)
        parts.append(f"PI <b>{pi:.2f}</b> {badge(lbl, col)}")
    if lr is not None:
        lbl, col = lr_label(lr)
        parts.append(f"LR <b>{lr:.2f}</b> {badge(lbl, col)}")
    if parts:
        container.markdown(
            '<span class="compact-result">' + " &nbsp;|&nbsp; ".join(parts) + "</span>",
            unsafe_allow_html=True,
        )


def _parse(val):
    """Convert text input to float, return None if blank/invalid."""
    try:
        v = float(val)
        return v if v >= 0 else None
    except (TypeError, ValueError):
        return None


def vessel_panel(container, label: str, key: str, lr_mfv=None, color="#333"):
    """
    Render label + PSV/EDV inputs + derived results inside `container`.
    lr_mfv: MFV of the paired MCA for Lindegaard ratio (TICA only).
    Returns (psv, edv, mfv, ri, pi).
    """
    container.markdown(f'<div class="vessel-label" style="color:{color}">{label}</div>', unsafe_allow_html=True)
    c1, c2 = container.columns(2, gap="small")
    psv_raw = c1.text_input("PSV", placeholder="PSV cm/s", key=f"{key}_psv",
                             label_visibility="collapsed")
    edv_raw = c2.text_input("EDV", placeholder="EDV cm/s", key=f"{key}_edv",
                             label_visibility="collapsed")
    psv, edv = _parse(psv_raw), _parse(edv_raw)
    mfv, ri, pi = calc(psv, edv)
    lr = (lr_mfv / mfv) if (lr_mfv and mfv) else None
    show_derived(container, mfv, ri, pi, lr=lr)
    return psv, edv, mfv, ri, pi


# ── vessel sections (Right | Left side-by-side) ─────────────────────────────

st.markdown("**Vessel Measurements** &nbsp;<small>PSV&nbsp;·&nbsp;EDV in cm/s</small>",
            unsafe_allow_html=True)

# column headers
h_r, h_l = st.columns(2, gap="large")
h_r.markdown("<h4 style='color:#1a6eb5;letter-spacing:0.08em;margin:0'>RIGHT</h4>", unsafe_allow_html=True)
h_l.markdown("<h4 style='color:#c0392b;letter-spacing:0.08em;margin:0'>LEFT</h4>", unsafe_allow_html=True)

R, L = "#1a6eb5", "#c0392b"

# MCA
col_r, col_l = st.columns(2, gap="large")
psv_rmca, edv_rmca, mfv_rmca, ri_rmca, pi_rmca = vessel_panel(col_r, "Middle Cerebral Artery", "rmca", color=R)
psv_lmca, edv_lmca, mfv_lmca, ri_lmca, pi_lmca = vessel_panel(col_l, "Middle Cerebral Artery", "lmca", color=L)

# ACA
col_r, col_l = st.columns(2, gap="large")
psv_raca, edv_raca, mfv_raca, ri_raca, pi_raca = vessel_panel(col_r, "Anterior Cerebral Artery", "raca", color=R)
psv_laca, edv_laca, mfv_laca, ri_laca, pi_laca = vessel_panel(col_l, "Anterior Cerebral Artery", "laca", color=L)

# TICA (needs MCA MFV for Lindegaard)
col_r, col_l = st.columns(2, gap="large")
psv_rtica, edv_rtica, mfv_rtica, ri_rtica, pi_rtica = vessel_panel(
    col_r, "Terminal Int. Carotid", "rtica", lr_mfv=mfv_rmca, color=R)
psv_ltica, edv_ltica, mfv_ltica, ri_ltica, pi_ltica = vessel_panel(
    col_l, "Terminal Int. Carotid", "ltica", lr_mfv=mfv_lmca, color=L)

lr_right = (mfv_rmca / mfv_rtica) if (mfv_rmca and mfv_rtica) else None
lr_left  = (mfv_lmca / mfv_ltica) if (mfv_lmca and mfv_ltica) else None

# Vertebral
col_r, col_l = st.columns(2, gap="large")
psv_rva, edv_rva, mfv_rva, ri_rva, pi_rva = vessel_panel(col_r, "Vertebral Artery", "rva", color=R)
psv_lva, edv_lva, mfv_lva, ri_lva, pi_lva = vessel_panel(col_l, "Vertebral Artery", "lva", color=L)

emboli = st.radio("HITS (emboli)?",
                  ["Not assessed", "Yes – HITS present", "No – no HITS"],
                  horizontal=True)

# ── abbreviation legend ───────────────────────────────────────────────────
st.markdown("""
<div style='font-size:0.78rem;color:#555;line-height:1.7;margin-top:6px'>
<b>Abbreviations:</b>&nbsp;
PSV = Peak Systolic Velocity &nbsp;·&nbsp;
EDV = End Diastolic Velocity &nbsp;·&nbsp;
MFV = Mean Flow Velocity [(PSV + 2×EDV)/3] &nbsp;·&nbsp;
RI = Resistive Index [(PSV−EDV)/PSV] &nbsp;·&nbsp;
PI = Pulsatility Index [(PSV−EDV)/MFV] &nbsp;·&nbsp;
LR = Lindegaard Ratio [MCA‑MFV / TICA‑MFV]
</div>
""", unsafe_allow_html=True)

# ── summary table ─────────────────────────────────────────────────────────────

import pandas as pd

def _f(v, d=1): return f"{v:.{d}f}" if v is not None else "—"
def _mfv_interp(mfv):
    if mfv is None: return ""
    if mfv < 120:   return "Normal"
    if mfv < 150:   return "Mild vasospasm"
    if mfv < 200:   return "Moderate vasospasm"
    return "Severe vasospasm"
def _lr_interp(lr):
    if lr is None:  return ""
    if lr < 3.0:    return "Normal"
    if lr < 4.0:    return "Mild"
    if lr < 5.0:    return "Moderate"
    if lr < 6.0:    return "Mod-severe"
    return "Severe"

rows = [
    ("R-MCA",  psv_rmca, edv_rmca, mfv_rmca, ri_rmca, pi_rmca, None),
    ("L-MCA",  psv_lmca, edv_lmca, mfv_lmca, ri_lmca, pi_lmca, None),
    ("R-ACA",  psv_raca, edv_raca, mfv_raca, ri_raca, pi_raca, None),
    ("L-ACA",  psv_laca, edv_laca, mfv_laca, ri_laca, pi_laca, None),
    ("R-TICA", psv_rtica, edv_rtica, mfv_rtica, ri_rtica, pi_rtica, lr_right),
    ("L-TICA", psv_ltica, edv_ltica, mfv_ltica, ri_ltica, pi_ltica, lr_left),
    ("R-VA",   psv_rva, edv_rva, mfv_rva, ri_rva, pi_rva, None),
    ("L-VA",   psv_lva, edv_lva, mfv_lva, ri_lva, pi_lva, None),
]

df = pd.DataFrame([
    {
        "Vessel":      r[0],
        "PSV (cm/s)":  _f(r[1]),
        "EDV (cm/s)":  _f(r[2]),
        "MFV (cm/s)":  _f(r[3]),
        "RI":          _f(r[4], 2),
        "PI":          _f(r[5], 2),
        "MFV Interp.": _mfv_interp(r[3]),
        "LR":          _f(r[6], 2),
        "LR Interp.":  _lr_interp(r[6]),
    }
    for r in rows
])

st.markdown("**Summary Table**")
st.dataframe(df, use_container_width=True, hide_index=True)

st.divider()

# ── report generation ────────────────────────────────────────────────────────

def fmt(val, decimals=1):
    return f"{val:.{decimals}f}" if val is not None else "___"


def vessel_block(name, psv, edv, mfv, ri, pi, lr=None):
    lines = [
        f"{name}:",
        f"   PSV: {fmt(psv)} cm/s, EDV: {fmt(edv)} cm/s, RI: {fmt(ri, 2)}",
        f"   Pulsatility index: {fmt(pi, 2)}",
        f"   MFV: {fmt(mfv)} cm/s",
    ]
    if lr is not None:
        lines.append(f"   Lindegaard ratio: {fmt(lr, 2)}")
    return "\n".join(lines)


emboli_line = {
    "Not assessed":       "Doppler images were not assessed for emboli.",
    "Yes – HITS present": "Doppler images demonstrate the presence of HITS suggestive of vascular emboli.",
    "No – no HITS":       "Doppler images do not demonstrate HITS.",
}[emboli]

report = f"""FINDINGS:

Grayscale images: The visualized vessels do not demonstrate any evidence of thrombus or stenosis.

{vessel_block("Right Middle Cerebral Artery", psv_rmca, edv_rmca, mfv_rmca, ri_rmca, pi_rmca)}

{vessel_block("Left Middle Cerebral Artery", psv_lmca, edv_lmca, mfv_lmca, ri_lmca, pi_lmca)}

{vessel_block("Right Anterior Cerebral Artery", psv_raca, edv_raca, mfv_raca, ri_raca, pi_raca)}

{vessel_block("Left Anterior Cerebral Artery", psv_laca, edv_laca, mfv_laca, ri_laca, pi_laca)}

{vessel_block("Right Terminal Internal Carotid", psv_rtica, edv_rtica, mfv_rtica, ri_rtica, pi_rtica, lr=lr_right)}

{vessel_block("Left Terminal Internal Carotid", psv_ltica, edv_ltica, mfv_ltica, ri_ltica, pi_ltica, lr=lr_left)}

{vessel_block("Right Vertebral Artery", psv_rva, edv_rva, mfv_rva, ri_rva, pi_rva)}

{vessel_block("Left Vertebral Artery", psv_lva, edv_lva, mfv_lva, ri_lva, pi_lva)}

{emboli_line}
"""

with st.expander("Generated Report (copy-ready)", expanded=False):
    st.code(report, language=None)

# ── reference table ──────────────────────────────────────────────────────────

with st.expander("Reference Values"):
    st.markdown("""
| Parameter | Threshold | Interpretation |
|-----------|-----------|----------------|
| MFV | < 120 cm/s | Normal |
| MFV | 120–150 cm/s | Mild vasospasm |
| MFV | 150–200 cm/s | Moderate vasospasm |
| MFV | > 200 cm/s | Severe vasospasm |
| PI | ≤ 1.2 | Normal |
| PI | > 1.2 | High resistance blood flow |
| Lindegaard Ratio | < 3.0 | Normal |
| Lindegaard Ratio | 3.0–3.99 | Mild vasospasm |
| Lindegaard Ratio | 4.0–4.99 | Moderate vasospasm |
| Lindegaard Ratio | 5.0–5.99 | Moderate-to-severe vasospasm |
| Lindegaard Ratio | ≥ 6.0 | Severe vasospasm |

**Formulas**
- MFV = (PSV + 2 × EDV) / 3  
- RI = (PSV − EDV) / PSV  
- PI = (PSV − EDV) / MFV  
- Lindegaard Ratio = MCA MFV / ipsilateral TICA MFV
""")
