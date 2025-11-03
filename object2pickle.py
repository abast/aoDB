from .core import aoDBDumper, aoDBDefault
import json 
import pickle

class Object2Pickle(aoDBDumper):
    @staticmethod
    def save(value, outpath = None):
        with open(outpath / 'data.pickle', 'wb') as f:
            pickle.dump(value, f)
    @staticmethod
    def load(outpath):
        with open(outpath / 'data.pickle', 'rb') as f:
            return pickle.load(f)   
