Level 1: add SequentialLSB strategy

"""Strategy pattern: bits kis tarteeb mein chhupen."""
import numpy as np

class EmbeddingStrategy:
    def order(self, size): raise NotImplementedError
    def embed(self, flat, bits):
        idx = self.order(flat.size)[:bits.size]
        flat[idx] = (flat[idx] & 0xFE) | bits
        return flat
    def extract(self, flat, nbytes):
        return np.packbits(flat[self.order(flat.size)[:nbytes * 8]] & 1).tobytes()

class SequentialLSB(EmbeddingStrategy):
    def order(self, size): return np.arange(size)
