#!/usr/bin/env python3

from typing import Literal
from typing import List

import logging
import os
import argparse
import random
import time
from enum import Enum

import uuid

from demand import DemandType
from generation.input_builder import generate_input_data
from generation.input_io import write_input_data
from generation.input_io import read_input_data
from generation.config import write_config
from generation.config import read_config
from generation.config import GenerationConfig
from validation.market_data import create_market_data
from validation.market_data import read_market_data
from validation.market_data import write_market_data

import numpy as np


def set_flag_done(done_path: str) -> None:
    """ Creates a file indicating that the algorithm has already executed in corresponding directory,
    so that no need to execute the code again.

    Arguments:
        done_path: The path of the indicating file.
    """
    with open(done_path, "w") as file_done:
        file_done.write("done.already")


def create_dataset(directory_path: str, memory_clean: bool=False) -> None:
    done_path: str = os.path.join(directory_path, "done.already")
    if os.path.isfile(done_path):
        return

    config = read_config(directory_path + "/config.txt")
    write_config(config, directory_path + "/config.txt")

    test_suffix_format = "{{:0>{width}}}.txt".format(width=len(str(config.SAMPLES_COUNT)))
    last_suf = test_suffix_format.format(config.SAMPLES_COUNT - 1)
    path_to_last = os.path.join(directory_path, "market_" + last_suf)

    if os.path.isfile(path_to_last):
        set_flag_done(done_path)
        return

    init_seed = config.RANDSEED
    random.seed(init_seed)
    np.random.seed(init_seed)

    input_data = generate_input_data(config)
    input_data.clean_helping_information()
    write_input_data(input_data, directory_path + "/input.txt")

    for i in range(config.SAMPLES_COUNT):
        np.random.seed(init_seed + i)
        random.seed(init_seed + i)
        test_suf = test_suffix_format.format(i)
        this_file_name = directory_path + "/market_" + test_suf
        next_file_name = directory_path + "/market_" + test_suffix_format.format(i + 1)
        if os.path.exists(this_file_name) and os.path.exists(next_file_name):
            logging.info("Ignoring: ", this_file_name)
            continue
        market_data = create_market_data(input_data, make_cleaning=memory_clean)
        write_market_data(market_data, directory_path + "/market_" + test_suf)
        del market_data

    set_flag_done(done_path)
    del input_data


def prepare_directory(directory_path, default_config):
    if not os.path.exists(directory_path):
        os.makedirs(directory_path)
    config_path = directory_path + "/config.txt"
    if not os.path.exists(config_path):
        if default_config is None:
            default_config = GenerationConfig()
        write_config(default_config, config_path)


class DatasetType(Enum):
    tiny: str = "DatasetType.tiny"
    medium: str = "DatasetType.medium"
    small: str = "DatasetType.small"


def main(args):
    root_dir = args.rootdir
    address_default_config = root_dir + '/default_config.txt'
    default_config = read_config(address_default_config)
    write_config(default_config, address_default_config)

    if args.testdir:
        create_dataset(args.testdir, args.memory_tricks)
        return

    # (630, 343) -- by information from http://www.maerskline.com/en-zw/about/facts-figures on 17.09.2016
    required_types: List[Literal[DatasetType.tiny, DatasetType.small, DatasetType.medium]] = list()

    if args.size == "tiny":
        required_types.append(DatasetType.tiny)
    elif args.size == "small":
        required_types.append(DatasetType.small)
    elif args.size == "medium":
        required_types.append(DatasetType.medium)
    else:
        raise ValueError("Unknown datasize provided. Should be one of (tiny|small|medium)")

    for dataset in required_types:
        if dataset is DatasetType.medium:
            port_vessel_proba = [
                (20, 36, 0.8, True)
            ]
        elif dataset is DatasetType.small:
            port_vessel_proba = [
               (10, 5, 0.9, False),
                (8, 3, 0.9, False)
            ]
        elif dataset is DatasetType.tiny:
            port_vessel_proba = [
                (3, 1, 0.9, False), (2, 1, 0.9, False), (5, 1, 0.95, False)
            ]
        else:
            raise ValueError("Unknown DatasetType")

        demand_type = [("exponential", DemandType.exponential), ("linear", DemandType.linear)]

        # (name, period_len, pricing_stage_count, start_pricing_shift)
        period_len_config = [("short", "simple", 45, 1, 15), ("long", "artificial", 90, 2, 30)]

        for port_count, vessel_count, store_proba, memory_tricks in port_vessel_proba:
            default_config.port_config.PORT_COUNT = port_count
            default_config.vessel_config.VESSEL_COUNT = vessel_count
            default_config.economic_config.ITINERARY_SELECTION_RATIO = store_proba
            for name_demand, type_demand in demand_type:
                default_config.SPOT_DEMAND_TYPE = type_demand
                default_config.LONG_DEMAND_TYPE = type_demand
                for entry in period_len_config:
                    period_name, data_type, period_len, pricing_stage_count, start_pricing_shift = entry
                    status_array = [True, False]
                    if port_count >= 6:
                        status_array = [True]
                    for stages_status in status_array:
                        if period_name == "short" and port_count + vessel_count > 15:
                            continue
                        if period_name == "long" and port_count + vessel_count <= 10:
                            continue
                        if stages_status:
                            speed_type = "_fast"
                        else:
                            speed_type = "_slow"
                        dataset_directory_name = ("data_" + data_type + "_ports_{0}_vessels_{1}_period_" + period_name
                                                  + "_demand_" + name_demand + speed_type).format(
                            port_count, vessel_count
                        )
                        default_config.USE_PRICING_STAGES = stages_status
                        default_config.USE_INPUT_MAERSK = False
                        if period_name == "short":
                            default_config.USE_INPUT_SIMPLE_CYCLES = True
                            default_config.SIMPLE_CYCLE_COUNT = vessel_count
                        elif period_name == "long":
                            default_config.USE_INPUT_SIMPLE_CYCLES = False
                        default_config.vessel_config.FULL_TIME_PERIOD = period_len
                        default_config.event_config.PRICING_STAGES = pricing_stage_count
                        default_config.event_config.START_PRICING_SHIFT = start_pricing_shift
                        directory_path = root_dir + "/" + dataset_directory_name
                        prepare_directory(directory_path, default_config)
                        create_dataset(directory_path, memory_tricks)


def setup_logging(logging_directory: str, console_debug: bool) -> None:
    """ Setups general logging.

    Arguments:
        logging_directory: Directory to store log files.
        console_debug: If console should output debug
            information (INFO by default).
    """
    if not os.path.exists(logging_directory):
        os.makedirs(logging_directory)

    handler: logging.Handler
    for handler in logging.root.handlers[:]:
        logging.root.removeHandler(handler)

    logger: logging.Logger = logging.getLogger()
    logger.setLevel(logging.DEBUG)

    uuid_number: uuid.UUID = uuid.uuid4()
    time_number: int = int(time.time())

    debug_file_handler: logging.FileHandler = logging.FileHandler(
        os.path.join(logging_directory, 'debug_{}_{}.log'.format(time_number, uuid_number)))
    debug_file_handler.setLevel(logging.DEBUG)

    info_file_handler: logging.FileHandler = logging.FileHandler(
        os.path.join(logging_directory, 'main_{}_{}.log'.format(time_number, uuid_number)))
    info_file_handler.setLevel(logging.INFO)

    console_handler: logging.StreamHandler = logging.StreamHandler()
    console_handler.setLevel(logging.DEBUG if console_debug else logging.INFO)

    formatter: logging.Formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s')
    handlers: List[logging.Handler] = [debug_file_handler, info_file_handler, console_handler]

    handler_item: logging.Handler
    for handler_item in handlers:
        handler_item.setFormatter(formatter)
        logger.addHandler(handler_item)


def parse_arguments() -> argparse.Namespace:
    description: str = "Creates datasets for testing purposes."
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description)
    parser.add_argument("-s", "--size", type=str, default=None, help="(tiny|small|medium)")
    parser.add_argument("-r", "--rootdir", default="../presets",
                        help='Root directory to generate test datasets, or to use available preset configurations.')
    parser.add_argument("-t", "--testdir", default=None,
                        help="Path to a directory with a single test config to generate a particular test.")
    parser.add_argument("-m", "--memory-tricks", action="store_true",
                        help="Whether to perform memory management during test generation. ")
    parser.add_argument("-l", "--logging-dir", default=".../presets/logs/",
                        help="Directory to store logs.")
    parser.add_argument("-c", "--console-debug", action="store_true",
                        help="If set, outputs debug-level logging to console. ")
    args: argparse.Namespace = parser.parse_args()
    return args


if __name__ == '__main__':
    args: argparse.Namespace = parse_arguments()
    setup_logging(args.logging_dir, args.console_debug)
    main(args)
