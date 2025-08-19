import numpy as np
import nibabel as nib
from nilearn import datasets, surface


import os
import tkinter as tk
from tkinter import filedialog

import sys

from nibabel.gifti import GiftiDataArray, GiftiImage
from nibabel.nifti1 import intent_codes, data_type_codes


def select_nii_file():
    root = tk.Tk()
    root.withdraw()
    file_path = filedialog.askopenfilename(
        title="Select NIfTI file",
        filetypes=[("NIfTI files", "*.nii *.nii.gz")],
    )
    root.destroy()
    return file_path


def convert_nii_to_gii(nii_file_path, output_prefix):
    # Load the NIfTI file
    masked_roi_total = nib.load(nii_file_path)

    # Fetch the surface meshes for fsaverage
    surf_mesh = datasets.fetch_surf_fsaverage(mesh="fsaverage")

    # Convert to surface data for left and right pial surfaces
    surf_data_left = surface.vol_to_surf(
        masked_roi_total, surf_mesh["pial_left"], interpolation="nearest"
    )
    surf_data_right = surface.vol_to_surf(
        masked_roi_total, surf_mesh["pial_right"], interpolation="nearest"
    )

    # Save the surface data as GIFTI files
    save_gii(surf_data_left, f"{output_prefix}_left.gii")
    save_gii(surf_data_right, f"{output_prefix}_right.gii")


def save_gii(surf_data, filename):

    gimage = GiftiImage(
        darrays=[
            GiftiDataArray(
                surf_data.astype(np.float32),
                intent=intent_codes.code["NIFTI_INTENT_NONE"],
                datatype=data_type_codes.code["NIFTI_TYPE_FLOAT32"],
            )
        ]
    )
    gimage.to_filename(filename)


if __name__ == "__main__":
    # If a NIfTI file is provided as a command-line argument, use it
    if len(sys.argv) > 1:
        nii_file = sys.argv[1]
        if not os.path.isfile(nii_file):
            print(f"File not found: {nii_file}")
            exit(1)
    else:
        # Use file dialog to select NIfTI file
        nii_file = select_nii_file()
        if not nii_file:
            print("No file selected. Exiting.")
            exit(1)

    # Output prefix: same folder, same base name as NIfTI file
    base = os.path.splitext(os.path.basename(nii_file))[0]
    if base.endswith(".nii"):
        base = base[:-4]
    output_prefix = os.path.join(os.path.dirname(nii_file), base)
    convert_nii_to_gii(nii_file, output_prefix)
    print(
        f"Converted {nii_file} to GIFTI files: {output_prefix}_left.gii and {output_prefix}_right.gii"
    )
