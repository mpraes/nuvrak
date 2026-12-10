"""
Plot Aggregated Spark Results with Matplotlib

Category: dataframe
Tags: matplotlib, visualization, driver, barh
Status: collected

Plots collected Spark driver results as an annotated horizontal bar chart using matplotlib.
"""

import matplotlib.pyplot as plt

def plot(delays):
    airlines = [d[0] for d in delays]
    minutes = [d[1] for d in delays]
    index = list(range(len(airlines)))
    fig, axe = plt.subplots()
    bars = axe.barh(index, minutes)
    for idx, air, mins in zip(index, airlines, minutes):
        if mins > 0:
            bars[idx].set_color("#d9230f")
            axe.annotate(" %0.0f min" % mins, xy=(mins + 1, idx + 0.5), va="center")
        else:
            bars[idx].set_color("#469408")
            axe.annotate(" %0.0f min" % mins, xy=(10, idx + 0.5), va="center")
    plt.yticks([idx + 0.5 for idx in index], airlines)
    plt.grid(axis="x", color="white", linestyle="-")
    plt.title("Total Minutes Delayed per Airline")
    plt.show()
