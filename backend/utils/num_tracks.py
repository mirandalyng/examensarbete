# --- Imports ---
import pandas as pd
from utils.filter_decades import filter_by_decades
from utils.filter_genres import filter_by_genre
from utils.randomize import randomize


# --- Track Selection ---
def num_of_tracks(df, count, decades=None, genres=None, seed=None) -> pd.DataFrame:
    """Filters the dataset by optional decades and genres, then returns a random sample of `count` tracks."""
    pool = df
    if decades:
        pool = filter_by_decades(pool, decades)
    if genres:
        pool = filter_by_genre(pool, genres)

    return randomize(pool, count, seed)
