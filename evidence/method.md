[English report](../README.md) ｜ [日本語の報告](../README.ja.md)

# Matching the two sheets

The question is whether the same drawing recurs across large areas of each sheet. Similar shop scenes could share a few motifs. For a check, the same procedure also pairs each Amsterdam sheet with the opposite sheet in the University of Tokyo set.

| Amsterdam → target | Candidate pairs | Used for fitting | Held out | Within 5 px on held-out set | Median held-out error |
|---|---:|---:|---:|---:|---:|
| Left → University left | 693 | 352 | 341 | 311 | 1.58 px |
| Right → University right | 1,084 | 504 | 580 | 536 | 1.55 px |
| Left → University right | 23 | 8 | 15 | No supported fit | — |
| Right → University left | 40 | 20 | 20 | No supported fit | — |
| Left → Ad Museum joint photograph | 647 | 348 | 299 | 288 | 0.73 px |
| Right → Ad Museum joint photograph | 1,289 | 604 | 685 | 652 | 0.71 px |

1. Read grayscale pixels from the unmodified files in [images.csv](images.csv). Find SIFT descriptors on each image. Keep reciprocal nearest neighbours passing a 0.75 ratio test in both directions. Discard repeated positions rounded to the nearest pixel.
2. Divide the source sheet into four columns and six rows. Fit an affine transform on alternating cells of this checkerboard. OpenCV RANSAC uses a five-pixel threshold and requires at least ten fitting pairs and ten agreeing pairs to report a transform.
3. Measure Euclidean error on the remaining cells in target pixels. The target widths are 865 px (University left), 866 px (University right) and 1,600 px (Ad Museum joint photograph). Compare counts within each target. The latter includes a ruler and both sheets, so the scales differ.

These are spatial checks on visually distinctive points. Their errors are correlated. The counts do not estimate a probability or establish dates, meanings, or shared blocks.

## Reproduction

Run from this directory with Python, NumPy and OpenCV. The first comparison uses the four included images. For the optional second comparison use [frame 2, 1,600 px](https://kokusho.nijl.ac.jp/api/iiif/100388073/v4/ADMC/ADMC-00110/ADMC-00110-00001.tif/full/1600,/0/default.jpg) from the [Ad Museum Tokyo record](https://kokusho.nijl.ac.jp/biblio/100388073/2?ln=ja) as a local file. The image is not redistributed here.

```sh
python3 -m pip install numpy==2.0.2 opencv-python-headless==4.12.0.88
python3 compare.py
python3 compare.py --ad /path/to/frame-2.jpg
```

Results can vary slightly by platform. Source coordinates (x,y) map to (a·x+b·y+c, d·x+e·y+f) with the origin at the top left. The point tables include all candidates for reported transforms.

[University results](comparison.csv) · [Points](points.csv) · [Ad Museum results](ad-comparison.csv) · [Points](ad-points.csv)

## 画像照合の読み方

ゴッホ美術館本を縦6行、横4列に分け、市松模様の半分で位置を合わせ、残した半分でずれを測った。東大本と左右を取り違えた場合、安定した変換は得られなかった。別の確認として、アドミュージアム東京の一枚の写真に対して左右の図を別々に照合した。数値は図柄の一致を見る補助で、同じ版木、年代、風刺の意味までは判定できない。
