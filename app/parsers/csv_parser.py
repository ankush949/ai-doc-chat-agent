from pathlib import Path

import pandas as pd


def parse_csv(file_path: Path) -> tuple[str, dict]:
    dataframe = pd.read_csv(file_path)
    text = dataframe.to_csv(index=False)
    return text, {"rows": len(dataframe), "columns": list(dataframe.columns)}
