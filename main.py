"""First version: copy entry.png to the output folder."""

import os
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(HERE / "entry.png", out / "entry.png")
    print("copied entry.png")


if __name__ == "__main__":
    main()
