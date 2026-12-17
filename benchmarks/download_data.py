# ruff: noqa: S607
"""Download checksum-pinned experiment inputs and export Nutrimouse from R."""

import hashlib
import json
from pathlib import Path
import subprocess
import urllib.request

ROOT = Path(__file__).resolve().parents[1]


def fetch_artifact(item, root=ROOT):
    """Fetch one pinned artifact, validating existing files as well as downloads."""
    path = root / item["path"]
    if path.exists():
        content = path.read_bytes()
    else:
        request = urllib.request.Request(
            item["url"], headers={"User-Agent": "statsmodels-cca-benchmarks"}
        )
        with urllib.request.urlopen(request, timeout=90) as response:
            content = response.read()
    if hashlib.sha256(content).hexdigest() != item["sha256"]:
        raise ValueError(f"Checksum mismatch: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    print(f"Verified {item['path']}")
    return path


def main():
    """Prepare all real data and independent reference sources."""
    manifest = json.loads((ROOT / "data/sources.json").read_text())
    for item in manifest["artifacts"]:
        fetch_artifact(item)
    script = r"""
if (dir.exists(".r-library")) {
    .libPaths(c(normalizePath(".r-library"), .libPaths()))
}
stopifnot(requireNamespace("CCA", quietly=TRUE),
          as.character(packageVersion("CCA")) == "1.2.2")
data("nutrimouse", package="CCA")
out <- "data/raw/nutrimouse"
dir.create(out, recursive=TRUE, showWarnings=FALSE)
for (view in c("gene", "lipid")) {
    write.table(as.matrix(nutrimouse[[view]]),
                file.path(out, paste0(view, ".csv")),
                sep=",", row.names=FALSE, col.names=FALSE)
}
"""
    subprocess.run(["Rscript", "-e", script], cwd=ROOT, check=True)
    print("Prepared Nutrimouse (40 subjects) and paired TCGA (150 train / 70 test).")


if __name__ == "__main__":
    main()
