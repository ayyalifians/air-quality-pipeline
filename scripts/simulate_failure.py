"""Simulasi gagal yang aman: tambah/hapus satu file mentah berskema salah."""
import sys

import pandas as pd

from src import config

path = config.DATA_DIR / "raw" / "city=Surabaya" / "zz_rusak.parquet"

if sys.argv[1:] == ["inject"]:
    path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame({"city": ["Surabaya"]}).to_parquet(path, index=False)
    print("File rusak dibuat:", path)
elif sys.argv[1:] == ["fix"]:
    path.unlink(missing_ok=True)
    print("File rusak dihapus")
else:
    print("Pakai: python -m scripts.simulate_failure inject|fix")
