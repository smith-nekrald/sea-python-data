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

    Arguments:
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


def generate_debug_intersected_cycles_input(
        config: GenerationConfig, cycle_count: int) -> InputData:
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
    logging.info("Entered input_builder.generate_artificial_input.")
    input_data: InputData = InputData()
    random_container: RandomContainer = RandomContainer(config)
    process_ports_and_vessels_random(input_data, config, random_container)
    process_schedules_random(input_data, config, random_container)
    process_itineraries(input_data, config, random_container)
    process_allotments(input_data, config, random_container)
    process_events(input_data, config, random_container)
    return input_data


def generate_input_by_maersk_site( config: GenerationConfig, crawled_data: CrawlData) -> InputData:
    logging.info("Entered InputBuilder.generate_input_by_maersk_site.")
    generator = MaerskDataGenerator(config, crawled_data)
    input_data = generator.make_input_data()
    return input_data


def process_ports_and_vessels_random(
        input_data: InputData, config: GenerationConfig, random_container: RandomContainer):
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
        input_data: InputData, config: GenerationConfig, random_container: RandomContainer):
    fill_schedules(input_data, config, random_container)
    logging.info("Finished fill_schedules.")
    logging.info("Finished process_schedules_random")


def process_schedules_cycles_debug(input_data: InputData, config: GenerationConfig,
                                   random_container: RandomContainer, cycle_count: int):

    fill_schedules_cycles_debug(input_data, config, random_container, cycle_count)
    logging.info("Finished fill_schedules_cycle_debug")
    logging.info("Finished process_schedules_cycles_debug")


