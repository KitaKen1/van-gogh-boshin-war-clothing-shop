"""Compare the four unmodified catalogue images, offline. Outputs CSV only.
Tested with opencv-python-headless 4.12.0.88 and NumPy 2.0.2.
"""
from pathlib import Path
import csv
import argparse
import cv2 as cv
import numpy as np

ROOT = Path(__file__).resolve().parent
cv.setNumThreads(1)
cv.setRNGSeed(171)
sift = cv.SIFT_create()
bf = cv.BFMatcher(cv.NORM_L2)


def features(name):
    path = args.ad if name == "ad-both" else ROOT / "images" / (name + ".jpg")
    im = cv.imread(str(path), cv.IMREAD_GRAYSCALE)
    if im is None:
        raise ValueError(f"Cannot load {path}")
    kp, desc = sift.detectAndCompute(im, None)
    return np.array([k.pt for k in kp]), desc, np.array(im.shape[::-1])


def good(a, b):
    return {(m.queryIdx, m.trainIdx): m.distance / n.distance
            for m, n in bf.knnMatch(a, b, k=2) if m.distance < 0.75*n.distance}


def compare(source, target):
    a, da, size = features(source)
    b, db, _ = features(target)
    rev = good(db, da)
    pairs = sorted((max(r, rev[j, i]), i, j) for (i, j), r in good(da, db).items()
                   if (j, i) in rev)
    # Discard duplicate orientations at the same location on either image.
    seen_a, seen_b, keep = set(), set(), []
    for ratio, i, j in pairs:
        pa, pb = tuple(a[i].round()), tuple(b[j].round())
        if pa not in seen_a and pb not in seen_b:
            keep.append((i, j))
            seen_a.add(pa)
            seen_b.add(pb)
    row = dict(source=source, target=target, mutual_unique=len(keep))
    if not keep:
        return row, []
    ia, ib = np.array(keep).T
    x, y = a[ia], b[ib]
    cells = np.floor(x / size * [4, 6]).astype(int)
    hold = cells.sum(axis=1) % 2 == 1
    row.update(fit_n=int(sum(~hold)), test_n=int(sum(hold)))
    if sum(~hold) < 10:
        return row, []
    M, consensus = cv.estimateAffine2D(x[~hold], y[~hold], method=cv.RANSAC,
                               ransacReprojThreshold=5, maxIters=5000,
                               confidence=0.999, refineIters=10)
    if M is None or int(consensus.sum()) < 10:
        return row, []
    error = np.linalg.norm(x @ M[:, :2].T + M[:, 2] - y, axis=1)
    ok = error <= 5
    row.update(fit_within5=int(sum(ok & ~hold)), test_within5=int(sum(ok & hold)),
               test_median_px=round(float(np.median(error[hold])), 2) if hold.any() else '',
               cells_within5=len(set(map(tuple, cells[ok]))))
    row.update(zip('abcdef', np.round(M.ravel(), 8)))
    details = [[source, target, *np.round(p, 3), *np.round(q, 3),
                'test' if h else 'fit', round(e, 3)] for p, q, h, e in zip(x, y, hold, error)]
    return row, details


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ad', type=Path, help='Optional 1600-pixel Ad Museum Tokyo image, frame 2')
    args = parser.parse_args()
    prefix = 'ad-' if args.ad else ''
    rows, points = [], []
    for side, partner in (('la', 'ra') if args.ad else ('ll', 'rr', 'lr', 'rl')):
        row, detail = compare('vgm-' + side, 'ad-both' if args.ad else 'tokyo-' + partner)
        rows.append(row)
        points.extend(detail)
    with (ROOT / (prefix + 'comparison.csv')).open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    with (ROOT / (prefix + 'points.csv')).open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow('source target x y X Y subset error_px'.split())
        w.writerows(points)
    print((ROOT / (prefix + 'comparison.csv')).read_text())
