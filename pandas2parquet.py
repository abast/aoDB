from .core import aoDBDumper, aoDBDefault
import json 
import pandas as pd

class Pandas2Parquet(aoDBDumper, aoDBDefault):
    @staticmethod
    def check(value):
        if not isinstance(value, pd.DataFrame):
            return False
        if not all([isinstance(c, str) for c in value.columns]):
            return False
        return True
    @staticmethod
    def save(value, outpath = None):
        assert Pandas2Parquet.check(value)
        value.to_parquet(outpath / 'pandas.parquet')
    @staticmethod
    def load(outpath, columns = None):
        return pd.read_parquet(outpath / 'pandas.parquet', columns = columns)
