"""Tools for chapter 4 (Series 2, Volume I): Python <-> R cross-check, running notebooks.

The "bridge" is a temporary folder (environment variable CH4_TMP) where Python writes its results as CSV files; a hidden R block reads them back and
checks that it gets the same numbers. It is created at the start of the chapter, before the first R block (so the R session inherits the variable)."""
import atexit, os, re, shutil, tempfile

import nbformat
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook


def open_bridge():
    d = tempfile.mkdtemp(prefix="ch4_", dir=os.environ.get("TMPDIR"))
    os.environ["CH4_TMP"] = d
    atexit.register(shutil.rmtree, d, ignore_errors=True)
    return d


def bridge_write(df, name):
    """writes a pandas DataFrame to the bridge (index dropped) so that R can read it back"""
    df.to_csv(os.path.join(os.environ["CH4_TMP"], name + ".csv"), index=False)


def strip_colors(text):
    return re.sub(r"\x1b\[[0-9;]*m", "", text)


def run_notebook(cells, work_dir):
    """builds a notebook from a list of (type, source) pairs, then runs it IN ORDER in a fresh Python kernel.
    Returns (notebook, error message or None)."""
    nb = new_notebook(cells=[new_markdown_cell(s) if t == "md" else new_code_cell(s) for t, s in cells])
    try:
        NotebookClient(nb, timeout=120, kernel_name="python3", resources={"metadata": {"path": work_dir}}).execute()
        return nb, None
    except CellExecutionError as e:
        return nb, strip_colors(str(e)).strip().splitlines()[-1]


def text_outputs(nb):
    """text of the outputs (stdout and results) of each code cell of an executed notebook"""
    res = []
    for c in nb.cells:
        if c.cell_type != "code":
            continue
        t = ""
        for o in c.get("outputs", []):
            if o.output_type == "stream":
                t += o.text
            elif o.output_type == "execute_result":
                t += o.data.get("text/plain", "")
        res.append(t.strip())
    return res
