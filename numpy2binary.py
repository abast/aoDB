from .core import aoDBDumper, aoDBDefault
import numpy as np
import json 

class Numpy2Binary(aoDBDumper, aoDBDefault):
    @staticmethod
    def check(value):
        return isinstance(value, np.ndarray)
    
    @staticmethod
    def save(arr, outpath = None):
        meta = {'dtype': arr.dtype.str,
                'shape': '_'.join(str(x) for x in arr.shape),
                'fname': 'numpy.bytes',
                'nbytes': str(np.prod(arr.shape) * arr.dtype.itemsize)}
        with open(outpath / 'numpy.meta', 'w') as f:
            json.dump(meta, f)
        arr.tofile(outpath / meta['fname'])

    @staticmethod
    def load(outpath, mode = 'memory', rows = None):
        assert mode in ['memory', 'shared_memory', 'memmap']
        if mode == 'shared_memory':
            raise NotImplementedError
        meta = load_meta(outpath)
        if mode == 'memmap':
            if rows is not None: 
                raise ValueError('loading specific rows is only supported with mode memory')
            arr = np.memmap(outpath / meta['fname'],
                    dtype=np.dtype(meta['dtype']),
                    mode='r',
                    offset=0,
                    shape=meta['shape'],
                    order='C')
            return arr
        elif mode == 'memory':
            return np.fromfile(outpath / meta['fname'],
                               offset=0,
                               dtype=meta['dtype']).reshape(meta['shape'])
        
def load_meta(outpath):
    with open(outpath / 'numpy.meta', 'r') as f:
        out = json.load(f)
    out['shape'] = tuple(int(o) for o in out['shape'].split('_'))
    out['nbytes'] = int(out['nbytes'])
    return out
