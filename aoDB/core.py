import os
import pathlib
import numpy as np
import pandas as pd
import json
import pickle
import shutil
import inspect
from .utils import Uninterruptible, DeleteIfNotSuccess

class aoDBDumper:
    pass

class aoDBDefault:
    pass

# specific dumper that makes a subfolder
class aoDB_subdb(aoDBDumper):
    @staticmethod
    def save(value, outpath = None):
        assert value is None
        with open(outpath / 'aoDB.core', 'w') as f:
            pass
    @staticmethod
    def load(outpath):
        return aoDB(outpath)
    
class aoDB:
    def __init__(self, path):
        assert isinstance(path, (pathlib.Path, str))
        if isinstance(path, str):
            path = pathlib.Path(path)
        dbcore_path = path / 'aoDB.core'
        # fresh init
        if not path.exists() and not dbcore_path.exists():
            print(f'initializing new aoDB at {path}')
            os.makedirs(path, exist_ok = True)
            with open(dbcore_path, 'w'):
                pass
        # cannot init
        elif path.exists() and not dbcore_path.exists():
            raise RuntimeError(f'The path {path} exists, but it is not a aoDB.')
        elif dbcore_path.exists():
            pass
        else:
            raise RuntimeError()
        self.path = path
    
    def _namecheck(self, name):
        assert isinstance(name, str)
        for i in name:
            if i not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_':
                raise RuntimeError("All characters must be alphanumeric or '_' or '-'")
        return True
                
    def save(self, name, value, dumper, overwrite = False, **kwargs):
        self._namecheck(name)
        assert issubclass(dumper, aoDBDumper)
        outpath = self.path / name
        if outpath.exists():
            raise RuntimeError(f'name {name} is already set')
        os.makedirs(outpath, exist_ok = False)
        # with Uninterruptible():
        with DeleteIfNotSuccess(outpath) as DINS:
            with open(outpath / 'aoDB.json', 'w') as f:
                json.dump({'dumper_name': dumper.__name__}, f)
                dumper.save(value, outpath = outpath, **kwargs)
                DINS.success = True
        
    def sub(self, name):
        if not name in self.keys():
            self.save(name, None, aoDB_subdb)
        return self[name]

        
    def __getitem__(self, name):
        self._namecheck(name)
        return self.load(name)
    
    def __delitem__(self, name):
        self._namecheck(name)
        if name in self.keys():
            shutil.rmtree(self.path / name)
            
    def __setitem__(self, name, value):
        for _, dumper in globals().items():
            if inspect.isclass(dumper) and issubclass(dumper, aoDBDefault) and issubclass(dumper, aoDBDumper):
                if dumper.check(value):
                    print(f'using dumper {dumper.__name__} for key {name}')
                    self.save(name, value, dumper)
                    return
        print(f'falling back to dumper {Object2Pickle.__name__}')
        self.save(name, value, Object2Pickle)
                
    def keys(self):
        return [p for p in os.listdir(self.path) if os.path.isdir(self.path / p)]
    
    def show_all_files(self):
        for root, dirs, files in os.walk(self.path):
            for file in files:
                print(os.path.join(root, file))

    def load(self, name, **kwargs):
        outpath = self.path / name
        with open(outpath / 'aoDB.json', 'r') as f:
            dumper_name = json.load(f)['dumper_name'] 
        dumper = globals()[dumper_name]
        return dumper.load(outpath, **kwargs)
    
from .numpy2binary import Numpy2Binary
from .object2pickle import Object2Pickle
from .pandas2parquet import Pandas2Parquet
