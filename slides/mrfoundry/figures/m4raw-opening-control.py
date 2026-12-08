"""Reproduce the opening control from M4Raw v1.6, 2022061203_T201.h5.

Usage: python m4raw-opening-control.py /path/to/2022061203_T201.h5
Requires numpy and h5py. Prints relative L2 errors against each stored RSS.
Data: Lyu et al., https://doi.org/10.5281/zenodo.8056074 (CC BY 4.0).
"""
import argparse
import hashlib
from pathlib import Path

import h5py
import numpy as np


def reconstruct(kspace):
    axes = (-2, -1)
    centered = np.fft.ifftshift(kspace, axes=axes)
    images = np.fft.ifft2(centered, axes=axes, norm="ortho")
    images = np.fft.fftshift(images, axes=axes)
    return np.linalg.norm(images, axis=0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("acquisition", type=Path)
    path = parser.parse_args().acquisition
    expected = "69c82e97c3e5ac7d2ea5f1581fa9df3ecc2b538df33b099e102edb8e37e11a19"
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        parser.error("The input differs from the M4Raw acquisition used in the talk.")
    with h5py.File(path) as acquisition:
        print("slice,full_data_relative_L2,missing_lines_relative_L2")
        for index, (kspace, reference) in enumerate(
            zip(acquisition["kspace"], acquisition["reconstruction_rss"])
        ):
            dropped = kspace.copy()
            dropped[:, :, 1::2] = 0
            full_error = np.linalg.norm(reconstruct(kspace) - reference)
            control_error = np.linalg.norm(reconstruct(dropped) - reference)
            scale = np.linalg.norm(reference)
            print(f"{index},{full_error / scale:.9g},{control_error / scale:.9g}")


if __name__ == "__main__":
    main()
