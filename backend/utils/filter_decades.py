# --- Imports ---
import pandas as pd


# --- Decade Filtering ---
# DECADES
def get_decades(df: pd.DataFrame) -> list[int]:
    """Returns all unique decades present in the dataset, sorted ascending (for selectbox/multiselect)."""
    return sorted(df["decade"].dropna().astype(int).unique().tolist())


def filter_by_decades(df: pd.DataFrame, decades: int | list[int]) -> pd.DataFrame:
    """
    Returns tracks from one or more decades.

    decades can be a single decade (1980) or a list ([1980, 1990]).
    An empty list or None returns the full DataFrame (no filter).
    """
    if decades is None:
        return df

    if isinstance(decades, int):
        decades = [decades]

    if len(decades) == 0:
        return df

    return df[df["decade"].isin(decades)]
