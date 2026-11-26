import re
from pathlib import Path

from wordfreq import top_n_list

ROOT = Path(__file__).resolve().parent.parent
system_words = set(Path("/usr/share/dict/words").read_text().split())
common = top_n_list("en", 30000)

words = sorted(
    {w for w in common if re.fullmatch(r"[a-z]{3,5}", w) and w in system_words}
)
(ROOT / "data" / "words.txt").write_text("\n".join(words) + "\n")
print(f"{len(words)} kata disimpan ke data/words.txt")
