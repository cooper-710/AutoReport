
from __future__ import annotations
from typing import Dict, Any, List
import os

def exec_notebook(nb_path: str) -> Dict[str, Any]:
    import nbformat
    ns: Dict[str, Any] = {}
    nb = nbformat.read(nb_path, as_version=4)
    for cell in nb.cells:
        if cell.cell_type == "code":
            code = "".join(cell.get("source", ""))
            exec(code, ns, ns)
    return ns

def render_player_pdf(nb_path: str, batter_id: int, name: str, start_date: str, end_date: str, out_dir: str, dpi=110) -> str:
    from pybaseball import statcast_batter
    import os
    os.makedirs(out_dir, exist_ok=True)

    ns = exec_notebook(nb_path)
    required = ["add_pitch_flags","generate_movement_plot","generate_pitch_table","save_compressed_image","combine_images_to_pdf","benchmarks"]
    for r in required:
        if r not in ns:
            raise RuntimeError(f"Notebook missing required: {r}")
    add_pitch_flags = ns["add_pitch_flags"]
    generate_movement_plot = ns["generate_movement_plot"]
    generate_pitch_table = ns["generate_pitch_table"]
    save_compressed_image = ns["save_compressed_image"]
    combine_images_to_pdf = ns["combine_images_to_pdf"]
    benchmarks = ns["benchmarks"]

    df = statcast_batter(start_date, end_date, batter_id, verbose=False)
    if df.empty:
        raise RuntimeError(f"No Statcast data for {name} between {start_date} and {end_date}")

    df = add_pitch_flags(df)
    mv_fig = generate_movement_plot(df, pitcher_name=name, include_density=True, return_fig=True)
    mv_path = os.path.join(out_dir, f"{name.replace(' ','_')}_movement.jpg")
    save_compressed_image(mv_fig, mv_path, dpi=dpi, quality=78)

    pt_fig = generate_pitch_table(df, benchmarks)
    pt_path = os.path.join(out_dir, f"{name.replace(' ','_')}_pitch_table.jpg")
    save_compressed_image(pt_fig, pt_path, dpi=dpi, quality=92)

    out_pdf = os.path.join(out_dir, f"{name.replace(' ','_')}_Report.pdf")
    combine_images_to_pdf([mv_path, pt_path], out_pdf)
    return out_pdf
