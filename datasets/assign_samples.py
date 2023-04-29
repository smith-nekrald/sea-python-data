#!/usr/bin/env python2

import os


def assign_samples(dirname, samples_count):
    lines = []
    with open(dirname + "/config.txt", "r") as fconf:
        for line in fconf:
            lines.append(line)
    second = lines[1].strip().split()
    second[1] = str(samples_count)
    lines[1] = " ".join(second) + "\n"
    with open(dirname + "/config.txt", "w") as fconf:
        for line in lines:
            fconf.write(line)


def assign_length(dirname, pre_period, active_period):
    lines = []
    with open(dirname + "/config.txt", "r") as fconf:
        for line in fconf:
            if "FULL_TIME_PERIOD" in line:
                splitted = line.strip().split()
                splitted[1] = str(active_period)
                line = " ".join(splitted) + "\n"
            if "START_PRICING_SHIFT" in line:
                splitted = line.strip().split()
                splitted[1] = str(pre_period)
                line = " ".join(splitted) + "\n"
            lines.append(line)
    with open(dirname + "/config.txt", "w") as fconf:
        for line in lines:
            fconf.write(line)


for dirname in os.listdir("./"):
    if os.path.isdir(dirname):
        tokens = dirname.split("_")
        ports = int(tokens[3])
        vessels = int(tokens[5])
        if "maersk" in dirname:
            assign_length(dirname, 90, 180)
        elif "short" in dirname:
            assign_length(dirname, 15, 45)
        elif "long" in dirname:
            assign_length(dirname, 30, 90)
        else:
            raise RuntimeError("Unknown length!")

        if "maersk" in dirname:
            if ports <= 30:
                assign_samples(dirname, 50)
            else:
                assign_samples(dirname, 1)
        elif "simple" in dirname:
            assign_samples(dirname, 50)
        elif "artificial" in dirname:
            if ports <= 20:
                if "slow" in dirname:
                    assign_samples(dirname, 10)
                else:
                    assign_samples(dirname, 50)
            elif ports > 20 :
                assign_samples(dirname, 1)
            else:
                raise RuntimeError("Unknown situation: artificial dirname.")
        else:
            raise RuntimeError("Unknown case: dirname structure.")

