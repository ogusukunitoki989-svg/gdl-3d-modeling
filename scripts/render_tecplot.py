from pathlib import Path
import re
import shutil
import subprocess


ROOT = Path(__file__).resolve().parent
ASCII_DIR = Path(r"C:\tmp\tecplot_render_gdl")
OUTPUT_DIR = ROOT / "tecplot_render"

TEC360 = Path(r"L:\Program Files\Tecplot 2024\Tecplot 360 EX 2024 R1\bin\tec360.exe")
PREPLOT = Path(r"L:\Program Files\Tecplot 2024\Tecplot 360 EX 2024 R1\bin\preplot.exe")

CASES = [
    ("non_overlap_no_binder", "不重叠无粘连剂.dat", "不重叠无粘连剂_tecplot"),
    ("non_overlap_binder", "不重叠有粘连剂.dat", "不重叠有粘连剂_tecplot"),
    ("overlap_no_binder", "重叠无粘连剂.dat", "重叠无粘连剂_tecplot"),
    ("overlap_binder", "重叠加粘连剂.dat", "重叠加粘连剂_tecplot"),
]

VIEWS = {
    "3d": {
        "suffix": "_3d",
        "viewer": "X = 650 Y = -850 Z = 420",
        "psi": 60,
        "theta": 25,
    },
    "2d": {
        "suffix": "_2d",
        "viewer": "X = 150 Y = 150 Z = 1400",
        "psi": 0,
        "theta": 0,
    },
}


def run(command):
    subprocess.run(command, cwd=ROOT, check=True)


def zone_counts(dat_path):
    text = dat_path.read_text(encoding="utf-8", errors="ignore")
    names = re.findall(r'ZONE\s+T="([^"]+)"', text)
    counts = {
        "fiber": sum(name.startswith("Fiber") for name in names),
        "binder": sum(name.startswith("Binder") for name in names),
        "overlap": sum(name.startswith("Overlap") for name in names),
    }
    return counts


def zone_range(start, count):
    if count <= 0:
        return None
    return f"{start}-{start + count - 1}" if count > 1 else str(start)


def case_ranges(dat_path):
    counts = zone_counts(dat_path)
    fiber_range = zone_range(1, counts["fiber"])
    binder_start = counts["fiber"] + 1
    binder_range = zone_range(binder_start, counts["binder"])
    overlap_start = counts["fiber"] + counts["binder"] + 1
    overlap_range = zone_range(overlap_start, counts["overlap"])
    active = ",".join(part for part in [fiber_range, binder_range, overlap_range] if part)
    return counts, fiber_range, binder_range, overlap_range, active


def ensure_plt(title, dat_path):
    ASCII_DIR.mkdir(parents=True, exist_ok=True)
    plt_path = ASCII_DIR / f"{title}.plt"
    if plt_path.exists() and plt_path.stat().st_mtime >= dat_path.stat().st_mtime:
        return plt_path
    run([str(PREPLOT), str(dat_path), str(plt_path)])
    return plt_path


def fieldmap_style(fiber_range, binder_range, overlap_range):
    parts = []
    if fiber_range:
        parts.append(
            f"""
$!FIELDMAP [{fiber_range}]
  SHADE
    {{
    COLOR = BLUE
    }}
  MESH
    {{
    COLOR = BLUE
    LINETHICKNESS = 0.15
    }}
"""
        )
    if binder_range:
        parts.append(
            f"""
$!FIELDMAP [{binder_range}]
  SHADE
    {{
    COLOR = RED
    }}
  MESH
    {{
    COLOR = RED
    LINETHICKNESS = 0.15
    }}
"""
        )
    if overlap_range:
        parts.append(
            f"""
$!FIELDMAP [{overlap_range}]
  SHADE
    {{
    COLOR = PURPLE
    }}
  MESH
    {{
    COLOR = PURPLE
    LINETHICKNESS = 1.2
    }}
"""
        )
    return "".join(parts)


def macro_text(plt_path, output_path, ranges, view):
    _, fiber_range, binder_range, overlap_range, active = ranges
    style = fieldmap_style(fiber_range, binder_range, overlap_range)
    return f"""#!MC 1410
$!READDATASET  '"{plt_path}"'
  READDATAOPTION = NEW
  RESETSTYLE = YES
  ASSIGNSTRANDIDS = YES
  INITIALPLOTTYPE = CARTESIAN3D
  INITIALPLOTFIRSTZONEONLY = NO
  ADDZONESTOEXISTINGSTRANDS = NO
  VARLOADMODE = BYNAME
$!PLOTTYPE = CARTESIAN3D
$!ACTIVEFIELDMAPS = [{active}]
$!FIELDLAYERS
  SHOWMESH = YES
  SHOWSHADE = YES
  SHOWCONTOUR = NO
  SHOWEDGE = NO
{style}
$!THREEDAXIS
  XDETAIL{{SHOWAXIS = YES}}
  YDETAIL{{SHOWAXIS = YES}}
  ZDETAIL{{SHOWAXIS = YES}}
$!THREEDVIEW VIEWERPOSITION{{{view["viewer"]}}}
$!THREEDVIEW PSIANGLE = {view["psi"]}
$!THREEDVIEW THETAANGLE = {view["theta"]}
$!VIEW FIT
$!REDRAWALL
$!EXPORTSETUP EXPORTFORMAT = PNG
$!EXPORTSETUP IMAGEWIDTH = 1800
$!EXPORTSETUP EXPORTFNAME = "{output_path}"
$!EXPORT
$!QUIT
"""


def render_case(title, dat_name, output_base):
    dat_path = ROOT / dat_name
    ranges = case_ranges(dat_path)
    plt_path = ensure_plt(title, dat_path)
    outputs = []

    for view_name, view in VIEWS.items():
        ascii_output = ASCII_DIR / f"{title}{view['suffix']}.png"
        macro_path = ASCII_DIR / f"{title}{view['suffix']}.mcr"
        macro_path.write_text(macro_text(plt_path, ascii_output, ranges, view), encoding="utf-8")
        run([str(TEC360), "-b", "-p", str(macro_path)])

        workspace_output = OUTPUT_DIR / f"{output_base}{view['suffix']}.png"
        OUTPUT_DIR.mkdir(exist_ok=True)
        shutil.copyfile(ascii_output, workspace_output)
        outputs.append(workspace_output)

        if view_name == "3d":
            shutil.copyfile(ascii_output, OUTPUT_DIR / f"{output_base}.png")

    counts = ranges[0]
    print(f"{dat_name}: Fiber={counts['fiber']}, Binder={counts['binder']}, Overlap={counts['overlap']}")
    return outputs


if __name__ == "__main__":
    for case in CASES:
        for output in render_case(*case):
            print(output)
