"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                    THESIS FIGURE PIPELINE                                    ║
║                                                                              ║
║  Usage:                                                                      ║
║    1. Edit SELECTED_STATIONS in station_config.py                            ║
║    2. Run:  python run_pipeline.py                                           ║
║                                                                              ║
║  All output figures in output/ are regenerated automatically.                ║
║  Pass --pdf to also recompile the LaTeX thesis PDF afterwards.               ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import subprocess, sys, os, time

HERE    = os.path.dirname(os.path.abspath(__file__))
THESIS  = "/Users/shivamkanchole/Desktop/Dissertation_work/thesis"

# Pipeline steps: (script_name, human_readable_label)
STEPS = [
    ("analyse_stations.py",       "Station quality assessment (bar charts)"),
    ("select_best_stations.py",   "Station selection map + posterior profiles"),
    ("data_fit_validation.py",    "Data-fit validation (all stations + top-4 detail)"),
    ("verify_datafit_top5.py",    "Data-fit verification (posterior → forward)"),
    ("compare_niblett_bostick.py","Niblett-Bostick comparison (all + top-4 detail)"),
]

def run_step(script, label, step_num, total):
    print(f"\n{'─'*70}")
    print(f"  Step {step_num}/{total}: {label}")
    print(f"  Script: {script}")
    print(f"{'─'*70}")
    t0  = time.time()
    res = subprocess.run(
        [sys.executable, os.path.join(HERE, script)],
        cwd=HERE,
        capture_output=False,
    )
    elapsed = time.time() - t0
    if res.returncode != 0:
        print(f"\n  ✗ FAILED (exit code {res.returncode})")
        return False
    print(f"\n  ✓ Done in {elapsed:.1f}s")
    return True

def compile_pdf():
    print(f"\n{'═'*70}")
    print("  Compiling LaTeX thesis PDF (2 passes)…")
    print(f"{'═'*70}")
    for _ in range(2):
        res = subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", "main.tex"],
            cwd=THESIS,
            capture_output=True,
            text=True,
        )
        if res.returncode != 0:
            print("  ✗ pdflatex failed. Errors:")
            for line in res.stdout.splitlines():
                if line.startswith("!"):
                    print(f"    {line}")
            return False
    print("  ✓ PDF compiled → thesis/main.pdf")
    return True

def main():
    from station_config import SELECTED_STATIONS

    compile_pdf_flag = "--pdf" in sys.argv

    print(f"\n{'═'*70}")
    print("  THESIS FIGURE PIPELINE")
    print(f"{'═'*70}")
    print(f"  Selected stations: {SELECTED_STATIONS}")
    print(f"  Output directory : {os.path.join(HERE, 'output')}")
    if compile_pdf_flag:
        print(f"  LaTeX thesis     : {THESIS}/main.pdf  (will recompile)")
    print(f"{'═'*70}")

    failed = []
    for i, (script, label) in enumerate(STEPS, 1):
        ok = run_step(script, label, i, len(STEPS))
        if not ok:
            failed.append(script)

    print(f"\n{'═'*70}")
    if failed:
        print(f"  PIPELINE FINISHED WITH ERRORS in: {failed}")
    else:
        print("  ALL STEPS COMPLETED SUCCESSFULLY")

    if compile_pdf_flag:
        compile_pdf()

    print(f"{'═'*70}\n")

if __name__ == "__main__":
    main()
