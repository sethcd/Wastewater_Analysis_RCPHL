from pathlib import Path

import yaml


def load_target_config(path: str | Path) -> dict:
    """
    Loads a `.yaml` and returns a python readable dictionary for use in normalizing analysis.

    More maintainable than a static dictionary which would require modifying the source code.
    """
    #opening yaml
    with Path(path).open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    #error handling
    if not isinstance(config, dict):
        raise ValueError("Invalid target configuration.")

    if not {"targets", "submitters"}.issubset(config):
        raise ValueError("Missing required configuration sections.")

    #return nested dictionary of analytes and submitters defined in YAML
    return config