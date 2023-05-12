from typing import Dict
from typing import Tuple
from typing import TextIO
from typing import List

import logging
import datetime
from collections import Counter
from functools import reduce
from itertools import combinations
from itertools import chain

import numpy as np

from crawl.crawl import crawl_main
from crawl.maersk_data import CrawlData
from crawl.maersk_data import ScheduleEntry
from generation.input_data import InputData
from generation.random_container import RandomContainer
from generation.config import GenerationConfig
from generation.input_logic import fill_lease_cost
from generation.input_logic import compute_distance_matrix
from generation.input_logic import fill_port_array
from generation.input_logic import fill_geography_and_coordinates
from generation.input_logic import fill_spot_geography_coefficient
from generation.input_logic import fill_allotment_geography_coefficient
from generation.input_logic import fill_vessel_data_array
from generation.input_logic import compute_vessels_in_port
from generation.input_logic import fill_schedules
from generation.input_logic import compute_node_structure
from generation.input_logic import compute_arc_structure
from generation.input_logic import compute_itineraries
from generation.input_logic import compute_arc_costs
from generation.input_logic import adjust_hiring_costs_by_geography
from generation.input_logic import compute_itinerary_costs
from generation.input_logic import compute_itinerary_structure
from generation.input_logic import fill_itinerary_prepared_capacity
from generation.input_logic import fill_allotments
from generation.input_logic import compute_groups
from generation.input_logic import compute_allotment_entries_containing_arc
from generation.input_logic import fill_itinerary_show_rv
from generation.input_logic import fill_allotment_entries
from generation.input_logic import compute_allotment_entries_from_arc
from generation.input_logic import compute_allotment_entries_for_itinerary
from generation.input_logic import compute_events
from generation.input_logic import compute_itinerary_decline_costs
from generation.input_logic import compute_pricing_event_durations
from generation.input_logic import fill_spot_market_demand
from generation.input_logic import fill_itinerary_spot_return_price
from generation.input_logic import fill_schedules_cycles_debug
from generation.input_logic import _generate_random_port
from generation.input_logic import register_vessel
from generation.input_logic import register_port
from generation.input_logic import register_node
from generation.input_logic import register_path
from generation.input_logic import make_arcs_from_nodes


def process_itineraries(input_data: InputData, config: GenerationConfig, random_container: RandomContainer) -> None:
    fill_lease_cost(input_data, config, random_container)
    logging.info("Finished fill_lease_cost")
    compute_vessels_in_port(input_data, config, random_container)
    logging.info("Finished compute_vessels_in_port.")
    compute_node_structure(input_data, config, random_container)
    logging.info("Finished compute_node_structure.")
    compute_arc_structure(input_data, config, random_container)
    logging.info("Finished compute_arc_structure.")
    compute_itineraries(input_data, config, random_container)
    logging.info("Finished compute_itineraries.")
    compute_arc_costs(input_data, config, random_container)
    logging.info("Finished compute_arc_costs.")
    adjust_hiring_costs_by_geography(input_data, config, random_container)
    logging.info("Finished adjust_hiring_costs_by_geography")
    compute_itinerary_costs(input_data, config, random_container)
    logging.info("Finished compute_itinerary_costs.")
    compute_itinerary_decline_costs(input_data, config, random_container)
    logging.info("Finished compute_itinerary_decline_costs")
    compute_itinerary_structure(input_data, config, random_container)
    logging.info("Finished compute_itinerary_structure")
    fill_itinerary_prepared_capacity(input_data, config, random_container)
    logging.info("Finished fill_itinerary_prepared_capacity.")
    fill_itinerary_show_rv(input_data, config, random_container)
    logging.info("Finished fill_itinerary_show_rv.")
    fill_itinerary_spot_return_price(input_data, config, random_container)
    logging.info("Finished fill_itinerary_spot_return_price")
    logging.info("Finished process_itineraries.")


def process_allotments(
        input_data: InputData, config: GenerationConfig, random_container: RandomContainer):
    fill_allotment_entries(input_data, config, random_container)
    logging.info("Finished fill_allotment_entries.")
    compute_allotment_entries_from_arc(input_data, config, random_container)
    logging.info("Finished compute_allotments_from_arc.")
    compute_allotment_entries_containing_arc(input_data, config, random_container)
    logging.info("Finished compute_allotments_containing_arc.")
    compute_allotment_entries_for_itinerary(input_data, config, random_container)
    logging.info("Finished compute_allotments_for_itinerary.")
    fill_allotments(input_data, config, random_container)
    logging.info("Finished fill_allotments")
    compute_groups(input_data, config, random_container)
    logging.info("Finished compute_groups")
    logging.info("Finished process_allotments.")


def process_events(
        input_data: InputData, config: GenerationConfig, random_container: RandomContainer):
    compute_events(input_data, config, random_container)
    logging.info("Finished compute_events.")
    if not config.USE_PRICING_STAGES:
        compute_pricing_event_durations(input_data, config, random_container)
        logging.info("Finished compute_event_durations.")
    fill_spot_market_demand(input_data, config, random_container)
    logging.info("Finished fill_spot_market_demand")
    logging.info("Finished process_events.")

