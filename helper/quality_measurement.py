import math

import pandas as pd
import numpy as np
import cv2
import os

resolutions = ["800x600", "400x300", "200x150", "100x75"]
img_ids = []
images_types = ["combined", "combined_hlowq", "combined_hvlowq", "combined_vlowq"]

max_resolution = 800 * 600
min_resolution = 100 * 75

data = {}

def process_img(iid, output_dir):
    local_data_lrw = {
        "100x75_combined": 0.0,
        "100x75_combined_hlowq": 0.0,
        "100x75_combined_hvlowq": 0.0,
        "100x75_combined_vlowq": 0.0,
        "200x150_combined": 0.0,
        "200x150_combined_hlowq": 0.0,
        "200x150_combined_hvlowq": 0.0,
        "200x150_combined_vlowq": 0.0,
        "400x300_combined": 0.0,
        "400x300_combined_hlowq": 0.0,
        "400x300_combined_hvlowq": 0.0,
        "400x300_combined_vlowq": 0.0,
        "800x600_combined": 0.0,
        "800x600_combined_hlowq": 0.0,
        "800x600_combined_hvlowq": 0.0,
        "800x600_combined_vlowq": 0.0,
    }

    for resolution in resolutions:
        print("image: " + iid + " resolution: " + resolution)
        for img_type in images_types:
            img = pd.read_csv("./data/imgs/" + resolution + "/" + iid + "_" + resolution + "_" + img_type + ".csv",
                              header=None)
            img_arr = img.to_numpy()
            # unique_img_arr = np.unique(img_arr)
            thresh_avg = img_arr.mean()

            sobel_combined = np.uint8(img_arr)

            _, img_bw = cv2.threshold(sobel_combined, int(thresh_avg), 255, cv2.THRESH_BINARY)

            num_white = np.count_nonzero(img_bw == 255)

            row, column = img.shape

            w_quality = (num_white / (row * column))

            rw_quality = (row * column / max_resolution) - w_quality


            norm_resolution = (math.log2(row * column) - math.log2(min_resolution)) / (math.log2(max_resolution) - math.log2(min_resolution))
            lrw_quality = norm_resolution - w_quality

            local_data_lrw[resolution + "_" + img_type] = lrw_quality

            if not os.path.exists(output_dir + resolution):
                os.makedirs(output_dir + resolution)

            cv2.imwrite(output_dir + resolution + '/out_' + iid + '_' + resolution + '_' + img_type + '.png', img_bw)

            np.savetxt(output_dir + resolution + '/out_' + iid + '_' + resolution + '_' + img_type + '_bw.csv', img_bw,
                       delimiter=',', fmt='%d')

    data[iid] = local_data_lrw


if __name__ == "__main__":

    output_path = "./output/qualities/"
    if not os.path.exists(output_path):
        os.makedirs(output_path)

    quality_values_lrw = pd.DataFrame(columns=["id",
                                             "100x75_combined", "100x75_combined_hlowq", "100x75_combined_hvlowq",
                                             "100x75_combined_vlowq",
                                             "200x150_combined", "200x150_combined_hlowq",
                                             "200x150_combined_hvlowq",
                                             "200x150_combined_vlowq",
                                             "400x300_combined", "400x300_combined_hlowq",
                                             "400x300_combined_hvlowq",
                                             "400x300_combined_vlowq",
                                             "800x600_combined", "800x600_combined_hlowq",
                                             "800x600_combined_hvlowq",
                                             "800x600_combined_vlowq",
                                             ])

    filenames = os.listdir("./data/imgs/800x600")

    for filename in filenames:
        img_id = filename.split("_")[0]
        if img_id not in img_ids:
            img_ids.append(img_id)


    for img_id in img_ids:
        process_img(img_id, output_path)

    for imgid in data:
        quality_values_lrw.loc[len(quality_values_lrw)] = [imgid,
                                                       data[imgid]["100x75_combined"],
                                                       data[imgid]["100x75_combined_hlowq"],
                                                       data[imgid]["100x75_combined_hvlowq"],
                                                       data[imgid]["100x75_combined_vlowq"],
                                                       data[imgid]["200x150_combined"],
                                                       data[imgid]["200x150_combined_hlowq"],
                                                       data[imgid]["200x150_combined_hvlowq"],
                                                       data[imgid]["200x150_combined_vlowq"],
                                                       data[imgid]["400x300_combined"],
                                                       data[imgid]["400x300_combined_hlowq"],
                                                       data[imgid]["400x300_combined_hvlowq"],
                                                       data[imgid]["400x300_combined_vlowq"],
                                                       data[imgid]["800x600_combined"],
                                                       data[imgid]["800x600_combined_hlowq"],
                                                       data[imgid]["800x600_combined_hvlowq"],
                                                       data[imgid]["800x600_combined_vlowq"]
                                                       ]


    avg_row_lrw = quality_values_lrw.iloc[:, 1:].mean()
    avg_row_lrw = avg_row_lrw.tolist()
    quality_values_lrw.loc[len(quality_values_lrw)] = ["average"] + avg_row_lrw



    quality_values_lrw.to_csv(output_path + "quality_values_based_on_log_resolution_and_white_pixels.csv", index=False)

    columns = []

    for r in range(len(resolutions)-1, -1, -1):
        for q in ["L", "H"]:
            columns.append(resolutions[r] + "_" + q)

    final_quality_values = {
        "100x75_L": [avg_row_lrw[2]],
        "100x75_H": [(avg_row_lrw[0] + avg_row_lrw[1] + avg_row_lrw[3]) / 3],
        "200x150_L": [avg_row_lrw[6]],
        "200x150_H": [(avg_row_lrw[4] + avg_row_lrw[5] + avg_row_lrw[7]) / 3],
        "400x300_L": [avg_row_lrw[10]],
        "400x300_H": [(avg_row_lrw[8] + avg_row_lrw[9] + avg_row_lrw[11]) / 3],
        "800x600_L": [avg_row_lrw[14]],
        "800x600_H": [(avg_row_lrw[12] + avg_row_lrw[13] + avg_row_lrw[15]) / 3],
    }

    final_quality_values_df = pd.DataFrame(final_quality_values)


    final_quality_values_df.to_csv(output_path + "quality_values.csv", index=False)