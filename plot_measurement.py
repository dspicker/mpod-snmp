"""
This module can be used to plot data that was acquired with measurement.py
"""

import json
import os
import sys

import matplotlib
import matplotlib.dates
import matplotlib.ticker
import pandas as pd
from matplotlib import pyplot as plt

# matplotlib.use('tkagg')


def get_data_from_csv(_csv_path: str):
    csv_data = pd.read_csv(
        _csv_path, header=0, parse_dates=[1], date_format="%Y-%m-%d %H:%M:%S.%f"
    )
    csv_data = csv_data.rename(columns=lambda x: x.strip())
    return csv_data


def calc_mean_currents(_csv_path: str):
    csv_data = get_data_from_csv(_csv_path)
    mean_currents = []
    for i in range(8):
        current = csv_data.loc[(csv_data["Channel"] == i), ["Current nA"]].mean()
        # current = csv_data.loc[ (csv_data["Channel"] == i) & (csv_data["Voltage"] > 1590.0), ["Current nA"] ].mean()
        mean_currents.append(current.iat[0])

    for chan in mean_currents:
        print(f"{chan:8.2f}")


def calib_func(row):
    # calibration = [304.46, -14.90, 161.14, 150.04, -15.25, 187.31, 44.90, 256.30]
    # calibration = [-14.90, -14.90, 161.14, 150.04, -15.25, 187.31, 44.90, -15.25] # für mix.csv
    # return row["Current nA"] - calibration[int(row["Channel"])]
    # if ( row["Current nA"] < (calibration[int(row["Channel"])]+0.1 ) ) or row["Current nA"] < 0.0 :
    #    return 0.0
    return row["Current nA"]


def plot_u_i(_csv_path: str):
    csv_data = get_data_from_csv(_csv_path)
    # csv_data["calib Current"] = csv_data.apply(calib_func, axis=1)

    fig, ax = plt.subplots()

    # --- Plot each channel ---
    data_ch = pd.DataFrame()
    for i in range(8):
        data_ch = csv_data.loc[(csv_data["Channel"] == i)]
        # data_ch = csv_data.loc[ (csv_data["Channel"] == i) & (csv_data["calib Current"] > 0.0)]
        ax.plot(
            data_ch["Voltage"],
            data_ch["Current nA"],
            "o:",
            linewidth=0.7,
            label=str(f"Ch {i}"),
        )

    # --- Plot Sum of all channels ---
    # df_sum = csv_data.copy()
    ##df_sum.loc[ (df_sum["Channel"] == 99), "Current nA" ] = df_sum.loc[ (df_sum["Channel"] == 99), "Current nA" ].abs()
    ##df_sum = df_sum[["Index","Current nA"]].groupby("Index").sum()
    # df_sum = df_sum.loc[ (df_sum["Channel"] != 99) & (df_sum["Current nA"] >= 0.0) ][["Index","Current nA"]].groupby("Index").sum()
    # df_sum["Anode Voltage"] = data_ch["Voltage"].values
    # ax.plot(df_sum["Anode Voltage"], df_sum["Current nA"].abs(), '.', label=str("Sum Ch 0-7"))

    # --- Plot window current with corresponding anode voltage ---
    data_win = csv_data.loc[(csv_data["Channel"] == 99)]
    data_win["Anode Voltage"] = data_ch["Voltage"].values
    ax.plot(
        data_win["Anode Voltage"],
        data_win["Current nA"].abs(),
        "x:",
        label="Window (neg.)",
    )
    # ax.plot(data_win["Voltage"].abs(),data_win["Current nA"].abs(), 'x:', label=str("Window (neg.)"))

    # --- Make it look nice ---
    ax.set_title("HV Test")
    ax.set_xlabel("Anode Voltage / V")
    ax.set_ylabel("Current / nA")
    ax.grid(True)
    ax.grid(visible=True, which="minor", axis="y", linestyle=":", alpha=0.5)
    # ax.yaxis.set_major_locator(matplotlib.ticker.MultipleLocator(200.0))
    # ax.yaxis.set_minor_locator(matplotlib.ticker.AutoMinorLocator())
    # plt.yscale("log")
    ax.legend()
    y_max = csv_data["Current nA"].max()
    # ax.set_xlim((1590.0, 2050.0))
    # ax.set_ylim((-20.0, y_max+50))
    fig.tight_layout()
    plt.show()
    # plt.savefig("20250910.png")


def plot_t_i(_csv_path: str):
    csv_data = get_data_from_csv(_csv_path)
    # starttime = csv_data["Time"].iat[0]
    # print(starttime)
    csv_data["Timedelta"] = csv_data["Time"] - csv_data["Time"][0]
    csv_data["Timedelta"] = csv_data["Timedelta"].dt.total_seconds()
    # print(csv_data["Timedelta"])

    fig, ax = plt.subplots()

    data_ch = []
    for i in range(8):
        # data_ch.append(csv_data.loc[ (csv_data["Channel"] == i) & (csv_data["Current nA"] > 1.0) ] )
        data_ch.append(
            csv_data.loc[(csv_data["Channel"] == i) & (csv_data["Timedelta"] > 2)]
        )
        # data_ch.append(csv_data.loc[ (csv_data["Channel"] == i) ] )
        ax.plot(
            data_ch[i]["Timedelta"], data_ch[i]["Current nA"], "-", label=str(f"Ch {i}")
        )

    # --- Plot window current with corresponding anode voltage ---
    data_win = csv_data.loc[(csv_data["Channel"] == 99)]
    # data_win["Anode Voltage"] = data_ch["Voltage"].values
    ax.plot(
        data_win["Timedelta"], data_win["Current nA"].abs(), "-", label="Window (neg.)"
    )

    # ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%M:%S"))
    # locator = matplotlib.ticker.LinearLocator(10)
    # locator = matplotlib.dates.MinuteLocator()
    # ax.xaxis.set_major_locator(locator)
    ax.set_title("HV Test")
    ax.set_xlabel("Time / s")
    ax.set_ylabel("Current / nA")
    ax.legend()
    ax.grid(True)
    ax.grid(visible=True, which="minor", axis="y", linestyle="-", alpha=0.4)
    # ax.yaxis.set_major_locator(matplotlib.ticker.MultipleLocator(200.0))
    ax.yaxis.set_minor_locator(matplotlib.ticker.AutoMinorLocator())
    # ax.set_xlim((0.0, 270.0))
    # ax.set_ylim((-20.0, 1800.0))
    # fig.autofmt_xdate()
    plt.show()


def compare_channel(_ch_id: int = 0):
    files = {
        "chamber3_hv.csv": "no glue, sanarc",
        "glued_02_18.csv": "glue anode side, sanarc",
        "m_2025_02_27_11_03.csv": "glue both sides, sanarc",
        "n2_02_19.csv": "glue anode side, nitrogen",
        "m_2025_02_26_15_53.csv": "glue both sides, nitrogen",
    }

    fig, ax = plt.subplots(figsize=(16, 9))

    for file, description in files.items():
        fullpath = os.getcwd() + "/" + file
        csv_data = get_data_from_csv(fullpath)
        csv_data["calib Current"] = csv_data.apply(calib_func, axis=1)
        # chan_data = csv_data.loc[ (csv_data["Channel"] == _ch_id) & (csv_data["calib Current"] > 0.0)]
        chan_data = csv_data.loc[(csv_data["Channel"] == _ch_id)]
        ax.plot(
            chan_data["Voltage"], chan_data["calib Current"], "o:", label=description
        )

    ax.set_title(f"HV Test Channel {_ch_id} ")
    ax.set_xlabel("Voltage / V")
    ax.set_ylabel("Current / nA")
    ax.xaxis.set_minor_locator(matplotlib.ticker.AutoMinorLocator(2))
    ax.grid(which="both", linestyle="-")
    # plt.yscale("log")
    ax.legend()
    ax.set_xlim((1790.0, 2030.0))
    ax.set_ylim((-20.0, 1600.0))
    fig.subplots_adjust(left=0.07, top=0.93)
    fig.savefig(f"comparison_ch_{_ch_id}.png")
    print(f"Created file comparison_ch_{_ch_id}.png ")
    plt.show()


def compare_channels():
    file1 = os.getcwd() + "/" + "glued_02_18.csv"
    file2 = os.getcwd() + "/" + "chamber3_hv.csv"
    data_file1 = get_data_from_csv(file1)
    data_file2 = get_data_from_csv(file2)

    # differences = list()
    # for i in range(2):
    i = 1
    data1 = data_file1.loc[
        (data_file1["Channel"] == i) & (data_file1["Current nA"] > 1.0)
    ][["Voltage", "Current nA"]]
    data2 = data_file2.loc[
        (data_file2["Channel"] == i) & (data_file2["Current nA"] > 1.0)
    ][["Voltage", "Current nA"]]
    diff = data1["Current nA"] - data2["Current nA"]
    print(data1)
    print(data2)
    print(diff)


def apply_calibration(_csv_path: str, calib_json: str):
    csv_data = get_data_from_csv(_csv_path)
    data_grouped_chan = csv_data.groupby("Channel")

    with open(calib_json, "r", encoding="utf-8") as json_in:
        calib_result = json.load(json_in)
    print("done loading json")

    fig, ax = plt.subplots(figsize=(10, 6))

    for channel in calib_result:
        chan_data = data_grouped_chan.get_group(int(channel)).copy()
        m, b = calib_result[channel]
        # print(m, b)
        chan_data["calib current nA"] = chan_data["Current nA"] - (
            m * chan_data["Voltage"] + b
        )
        # print(chan_data)

        ax.plot(
            chan_data["Voltage"],
            chan_data["calib current nA"],
            "s-",
            linewidth=0.7,
            label=f"Ch. {channel}",
        )
        # ax.plot(chan_data["Voltage"], chan_data["Current nA"], "x:", linewidth=0.7, color=ax.lines[-1].get_color() )

    ax.grid(True)
    ax.set_title("HV-Test BP1-006 (calibration attempt) ")
    ax.set_xlabel("Voltage / V")
    ax.set_ylabel("Current / nA")
    ax.set_ylim(-2.5)
    ax.legend()
    plt.show()
    return csv_data


if __name__ == "__main__":
    # csv_filename = "chamber3_hv.csv"
    # csv_filename = "glued_02_18.csv"
    # csv_filename = "n2_02_26.csv"
    # csv_filename = "measurement.csv"
    # csv_filename = "m_2025_02_26_15_53.csv"
    # csv_filename ="m_2025_02_27_11_03.csv"

    csv_filename = sys.argv[1]
    if not csv_filename:
        sys.exit()
    csv_path = os.getcwd() + "/" + csv_filename

    # data_calibrated = apply_calibration(csv_path, "calib_iseg.json")

    #plot_u_i(csv_path)
    plot_t_i(csv_path)

    # channelnum = int( sys.argv[1] )
    # compare_channel(channelnum)
    # compare_channels()

    # csv_filename = "/home/dspicker/mpod_control/chamber3_hv.csv"
    # csv_data = pd.read_csv(csv_filename, header=0, parse_dates=[1], date_format="%Y-%m-%d %H:%M:%S")
    # csv_data = csv_data.rename(columns=lambda x: x.strip())
    # print(csv_data["Time"])
