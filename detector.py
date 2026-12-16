import numpy as np
from scipy.stats import chi2

class Detector:
    def score(self, pixels): raise NotImplementedError

class LSBPlaneAnalyzer(Detector):
    def plane(self, pixels): return (pixels & 1) * 255
    def score(self, pixels):
        """1 aur 0 ka balance (sirf maloomat, saboot nahi)."""
        return float((1 - abs((pixels & 1).mean() - 0.5) * 2) * 100)

class ChiSquareDetector(Detector):
    def score(self, pixels):
        flat, best = pixels.reshape(-1), 0.0
        for part in (0.05, 0.1, 0.25, 0.5, 1.0):  # shuru ke hisson ko test karo
            hist = np.bincount(flat[:int(flat.size * part)], minlength=256).astype(float)
            even, odd = hist[0::2], hist[1::2]
            exp = (even + odd) / 2
            ok = exp > 4
            if ok.sum() < 2: continue
            stat = (((even[ok] - exp[ok]) ** 2) / exp[ok]).sum()
            best = max(best, float(chi2.sf(stat, ok.sum() - 1)))
        return best * 100