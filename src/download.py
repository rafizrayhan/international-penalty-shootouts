"""Download the free international results data (github.com/martj42/international_results)."""
from pathlib import Path
from urllib.request import urlretrieve
BASE = "https://raw.githubusercontent.com/martj42/international_results/master"
out = Path(__file__).resolve().parents[1] / "data"
out.mkdir(exist_ok=True)
for name in ("results", "shootouts"):
    urlretrieve(f"{BASE}/{name}.csv", out / f"{name}.csv")
    print("saved", out / f"{name}.csv")
