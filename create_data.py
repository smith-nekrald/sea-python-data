#!/usr/bin/env python3

""" Entry point for data generation. Parses CLI arguments and decides on the further functions to call. """

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023
# (c) Smith School of Business, 2025

from typing import List
from typing import Optional
from typing import Tuple

import logging
import os
import argparse
import random
import time
from enum import Enum

import uuid

from demand import DemandType
from generation.input_data import InputData
from generation.input_builder import generate_input_data
from generation.input_io import write_input_data
from generation.config import write_config
from generation.config import read_config
from generation.config import GenerationConfig
from generation.random_container import RandomContainer
from validation.market_data import create_market_data
from validation.market_data import write_market_data
from validation.market_data import MarketData
from validation.shock import shock_market_data

import numpy as np


def set_flag_done(done_path: str) -> None:
    """ Creates a file indicating that the algorithm has already executed
    in corresponding directory, so that no need to execute the code again.

    Args:
        done_path: The path of the indicating file.
    """
    with open(done_path, "w") as file_done:
        file_done.write("done.already")


def create_dataset(directory_path: str, memory_clean: bool = False) -> None:
    """ Creates dataset specified in directory_path.

    Args:
        directory_path: The path to the directory.
        memory_clean: If true, memory management is more effective.
            Helps with large data generation jobs and small RAM amount.
    """
    done_path: str = os.path.join(directory_path, "done.already")
    if os.path.isfile(done_path):
        return

    config: GenerationConfig = read_config(directory_path + "/config.txt")
    write_config(config, directory_path + "/config.txt")

    test_suffix_format: str = "{{:0>{width}}}.txt".format(width=len(str(config.SAMPLES_COUNT)))
    last_suf: str = test_suffix_format.format(config.SAMPLES_COUNT - 1)
    path_to_last: str = os.path.join(directory_path, "market_" + last_suf)

    if os.path.isfile(path_to_last):
        set_flag_done(done_path)
        return

    init_seed: int = config.RANDSEED
    random.seed(init_seed)
    np.random.seed(init_seed)

    input_data: InputData = generate_input_data(config)
    input_data.clean_helping_information()
    write_input_data(input_data, directory_path + "/input.txt")

    ind: int
    for ind in range(config.SAMPLES_COUNT):
        np.random.seed(init_seed + ind)
        random.seed(init_seed + ind)
        test_suf: str = test_suffix_format.format(ind)
        this_file_name: str = directory_path + "/market_" + test_suf
        next_file_name: str = directory_path + "/market_" + test_suffix_format.format(ind + 1)
        if os.path.exists(this_file_name) and os.path.exists(next_file_name):
            logging.info("Ignoring: ", this_file_name)
            continue
        market_data: MarketData = create_market_data(input_data, make_cleaning=memory_clean)
        if config.shock_config.N_SHOCK_EVENTS > 0:
            shock_rv_container: RandomContainer.ShockContainer = RandomContainer.ShockContainer(config)
            shock_config: GenerationConfig.ShockConfig = config.shock_config
            shock_market_data(market_data, shock_config, shock_rv_container)
        write_market_data(market_data, directory_path + "/market_" + test_suf)
        del market_data

    set_flag_done(done_path)
    del input_data


def prepare_directory(directory_path: str, default_config: Optional[GenerationConfig]) -> None:
    """ Prepares directory for data generation.

    Args:
        directory_path: The path to directory.
        default_config: The default data generation configuration structure.
    """
    if not os.path.exists(directory_path):
        os.makedirs(directory_path)
    config_path: str = directory_path + "/config.txt"
    if not os.path.exists(config_path):
        if default_config is None:
            default_config = GenerationConfig()
        write_config(default_config, config_path)


class DatasetType(Enum):
    """ Enumerates dataset types. Data is supposed to have tiny, small or medium size. """
    tiny: str = "DatasetType.tiny"
    medium: str = "DatasetType.medium"
    small: str = "DatasetType.small"


def main(args: argparse.Namespace) -> None:
    """ Main entry point for dataset generation.

    Args:
        args: Parsed CLI arguments.
    """
    root_dir: str = args.rootdir
    address_default_config: str = root_dir + '/default_config.txt'
    default_config: GenerationConfig = read_config(address_default_config)
    write_config(default_config, address_default_config)

    if args.testdir:
        create_dataset(args.testdir, args.memory_tricks)
        return

    # (630, 343) -- by information from http://www.maerskline.com/en-zw/about/facts-figures on 17.09.2016
    required_types: List[DatasetType] = list()

    if args.size == "tiny":
        required_types.append(DatasetType.tiny)
    elif args.size == "small":
        required_types.append(DatasetType.small)
    elif args.size == "medium":
        required_types.append(DatasetType.medium)
    else:
        raise ValueError("Unknown datasize provided. Should be one of (tiny|small|medium)")

    port_vessel_proba: List[Tuple[int, int, float, bool]]
    dataset: DatasetType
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

        demand_type: List[Tuple[str, DemandType]] = [
            ("exponential", DemandType.exponential), ("linear", DemandType.linear)]

        # (name, period_len, pricing_stage_count, start_pricing_shift)
        period_len_config: List[Tuple[str, str, int, int, int]] = [
            ("short", "simple", 45, 1, 15), ("long", "artificial", 90, 2, 30)]

        port_count: int; vessel_count: int; store_proba: float; memory_tricks: bool
        for port_count, vessel_count, store_proba, memory_tricks in port_vessel_proba:
            default_config.port_config.PORT_COUNT = port_count
            default_config.vessel_config.VESSEL_COUNT = vessel_count
            default_config.economic_config.ITINERARY_SELECTION_RATIO = store_proba
            name_demand: str; type_demand: DemandType
            for name_demand, type_demand in demand_type:
                default_config.SPOT_DEMAND_TYPE = type_demand
                default_config.LONG_DEMAND_TYPE = type_demand
                entry: Tuple[str, str, int, int, int]
                for entry in period_len_config:
                    period_name: str; data_type: str
                    period_len: int; pricing_stage_count: int; start_pricing_shift: int
                    period_name, data_type, period_len, pricing_stage_count, start_pricing_shift = entry
                    status_array: List[bool] = [True, False]
                    if port_count >= 6:
                        status_array = [True]

                    stages_status: bool
                    for stages_status in status_array:
                        if period_name == "short" and port_count + vessel_count > 15:
                            continue
                        if period_name == "long" and port_count + vessel_count <= 10:
                            continue
                        speed_type: str
                        if stages_status:
                            speed_type = "_fast"
                        else:
                            speed_type = "_slow"
                        dataset_directory_name: str = ("data_" + data_type + "_ports_{0}_vessels_{1}_period_"
                                                       + period_name + "_demand_" + name_demand + speed_type).format(
                            port_count, vessel_count)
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
                        directory_path: str = root_dir + "/" + dataset_directory_name
                        prepare_directory(directory_path, default_config)
                        create_dataset(directory_path, memory_tricks)


def setup_logging(logging_directory: str, console_debug: bool) -> None:
    """ Setups general logging.

    Args:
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
    """ Specifies CLI arguments and parses them.

    Returns:
        The parsed CLI arguments.
    """
    description: str = "Creates datasets for testing purposes."
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description)
    parser.add_argument("-s", "--size", type=str, default=None, help="(tiny|small|medium)")
    parser.add_argument("-r", "--rootdir", default="experiment/datasets",
                        help='Root directory to generate test datasets, or to use available preset configurations.')
    parser.add_argument("-t", "--testdir", default=None,
                        help="Path to a directory with a single test config to generate a particular test.")
    parser.add_argument("-m", "--memory-tricks", action="store_true",
                        help="Whether to perform memory management during test generation. ")
    parser.add_argument("-l", "--logging-dir", default="experiment/logs/",
                        help="Directory to store logs.")
    parser.add_argument("-c", "--console-debug", action="store_true",
                        help="If set, outputs debug-level logging to console. ")
    args: argparse.Namespace = parser.parse_args()
    return args


if __name__ == '__main__':
    args: argparse.Namespace = parse_arguments()
    setup_logging(args.logging_dir, args.console_debug)
    main(args)
