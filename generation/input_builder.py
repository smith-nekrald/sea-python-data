""" Entry point for generating input data. The pivoting function is called generate_input_data. """

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023

import logging

from crawl.crawl import crawl_main
from crawl.maersk_data import CrawlData
from generation.input_data import InputData
from generation.random_container import RandomContainer
from generation.config import GenerationConfig
from generation.input_logic import compute_distance_matrix
from generation.input_logic import fill_port_array
from generation.input_logic import fill_geography_and_coordinates
from generation.input_logic import fill_spot_geography_coefficient
from generation.input_logic import fill_allotment_geography_coefficient
from generation.input_logic import fill_vessel_data_array
from generation.input_logic import fill_schedules
from generation.input_logic import fill_schedules_cycles_debug
from generation.common_builder import process_itineraries
from generation.common_builder import process_events
from generation.common_builder import process_allotments
from generation.maersk_builder import MaerskDataGenerator


def generate_input_data(config: GenerationConfig) -> InputData:
    """ Generates InputData according to the Generation Config.
    Decides what type of data is required (artificial, simple cycles
    or Maersk-based) and calls corresponding methods.

    Args:
        config: Generation config.

    Returns:
        Freshly generated input data.
    """
    if config.USE_INPUT_MAERSK:
        crawled_data: CrawlData = crawl_main()
        return generate_input_by_maersk_site(config, crawled_data)
    elif config.USE_INPUT_SIMPLE_CYCLES:
        return generate_debug_intersected_cycles_input(config, config.SIMPLE_CYCLE_COUNT)
    else:
        return generate_artificial_input(config)


def generate_debug_intersected_cycles_input(config: GenerationConfig, cycle_count: int) -> InputData:
    """ Generates data based on simple cycles (which are vessel geographic trajectories),
    intersected in a single point. This test datasets are helpful for debugging and visualizations.

    Args:
        config: Configuration for the generating process.
        cycle_count: The number of cycles to generate.

    Returns:
        Generated InputData.
    """
    logging.info("Entered input_builder.generate_debug_intersected_cycles_input.")
    input_data: InputData = InputData()
    random_container: RandomContainer = RandomContainer(config)
    process_ports_and_vessels_random(input_data, config, random_container)
    process_schedules_cycles_debug(input_data, config, random_container, cycle_count)
    process_itineraries(input_data, config, random_container)
    process_allotments(input_data, config, random_container)
    process_events(input_data, config, random_container)
    return input_data


def generate_artificial_input(config: GenerationConfig) -> InputData:
    """ Generates artificial data test sets, randomly. First ports and vessels,
    then schedules, then itineraries, then allotments, and then events.

    Args:
        config: Generation configuration.

    Returns:
        Generated InputData.
    """
    logging.info("Entered input_builder.generate_artificial_input.")
    input_data: InputData = InputData()
    random_container: RandomContainer = RandomContainer(config)
    process_ports_and_vessels_random(input_data, config, random_container)
    process_schedules_random(input_data, config, random_container)
    process_itineraries(input_data, config, random_container)
    process_allotments(input_data, config, random_container)
    process_events(input_data, config, random_container)
    return input_data


def generate_input_by_maersk_site(config: GenerationConfig, crawled_data: CrawlData) -> InputData:
    """ Generates semi-real datasets according to the Maersk scenarios.

    Args:
        config: Configuration for data generation.
        crawled_data: Crawled data from Maersk web portal.

    Returns:
        Generated semi-real data based on Crawled Maersk.
    """
    logging.info("Entered InputBuilder.generate_input_by_maersk_site.")
    generator: MaerskDataGenerator = MaerskDataGenerator(config, crawled_data)
    input_data: InputData = generator.make_input_data()
    return input_data


def process_ports_and_vessels_random(
        input_data: InputData, config: GenerationConfig, random_container: RandomContainer) -> None:
    """ Supplies InputData with artificially generated ports, geographies and vessels.

    Args:
        input_data: The InputData to fill (partially).
        config: Configuration for data generation.
        random_container: Container with pre-computed randomness.
    """
    fill_port_array(input_data, config, random_container)
    logging.info("Finished fill_port_array.")
    fill_geography_and_coordinates(input_data, config, random_container)
    logging.info("Finished fill_geography_uniform.")
    compute_distance_matrix(input_data, config, random_container)
    logging.info("Finished compute_distance_matrix")
    fill_spot_geography_coefficient(input_data, config, random_container)
    logging.info("Finished fill_spot_geography_coefficient.")
    fill_allotment_geography_coefficient(input_data, config, random_container)
    logging.info("Finished fill_allotment_geography_coefficient.")
    fill_vessel_data_array(input_data, config, random_container)
    logging.info("Finished fill_vessel_data_array.")
    logging.info("Finished process_ports_and_vessels_random")


def process_schedules_random(
        input_data: InputData, config: GenerationConfig, random_container: RandomContainer) -> None:
    """ Provides InputData with randomly generated schedules.

    Args:
        input_data: The InputData to fill with schedules.
        config: Configuration for data generation.
        random_container: Container with precomputed randomness.
    """
    fill_schedules(input_data, config, random_container)
    logging.info("Finished fill_schedules.")
    logging.info("Finished process_schedules_random")


def process_schedules_cycles_debug(input_data: InputData, config: GenerationConfig,
                                   random_container: RandomContainer, cycle_count: int) -> None:
    """ Provides InputData with schedules based on several geographical cycles intersecting in a point.

    Args:
        input_data: The InputData to fill with scheduels.
        config: Configuration for data Generation.
        random_container: Container with precomputed randomness.
        cycle_count: The number of cycles.
    """
    fill_schedules_cycles_debug(input_data, config, random_container, cycle_count)
    logging.info("Finished fill_schedules_cycle_debug")
    logging.info("Finished process_schedules_cycles_debug")
