# Watermark false alarm lab

A small Python program that shows why counting repeated word pairs can make a text-watermark detector flag honest writing.

It does two things:

1. Takes 20 different items, each a "hit" with chance 0.25, and compares three rules, by calculation and by random trials.
2. Runs a toy detector with 1000 different keys on a text or code file you choose, and shows how many keys flag it.

## Results of the 20-item experiment (by calculation)

| Rule | Honest samples flagged |
| --- | --- |
| Counted once, z above 3 | 0.39% |
| Counted five times, z above 3 | 10.18% |
| Counted once, exact test | 0.09% |

## Limits

- It splits text into words and punctuation, not the tokens a language model uses.
- It is not a copy of the Transformers detector, or of any other detector.
- The file check varies the key on one file. It is not a false alarm rate measured across many writers.
- The "watermarked" figures use a made-up hit chance of 0.5.
- A flag from this program says nothing about whether a person or a model wrote a file.

## Setup and run

You need Python 3.15 (tested on 3.15.3). No other packages are needed to run it.

    python main.py

## Downloads

- [Download Watermark-Lab.exe](https://github.com/polarvapourer/WaterMark-Lab/releases/download/v1.0.0/Watermark-Lab.exe)
- [View the latest release](https://github.com/polarvapourer/WaterMark-Lab/releases/latest)

## Test

    python -m unittest

## Build the Windows program

    python -m venv .venv
    .venv\Scripts\python -m pip install pyinstaller==6.22.3
    .venv\Scripts\python -m unittest
    .venv\Scripts\python -m PyInstaller --onefile --name WatermarkLab --icon assets/watermark-lab.ico --add-data "assets/watermark-lab.ico;assets" main.py

The program appears at dist\WatermarkLab.exe. It is not code-signed, so Windows SmartScreen may warn. The ready-built copy is available on the [Releases page](https://github.com/polarvapourer/WaterMark-Lab/releases/latest).

## References

Ye, Y. and Wang, W. (2026). Shipped cutoffs, honest writers: Auditing released text-watermark detectors on student essays and code. arXiv. Available at: https://arxiv.org/abs/2612.29805v1 .

This project is inspired by that paper. It does not reproduce its experiments and is not affiliated with its authors.

## License

MIT. See the [LICENSE](https://github.com/polarvapourer/WaterMark-Lab/blob/main/LICENSE) file.
