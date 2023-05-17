""" Implementation for methods, applied for generating dataset parts in both artificial and semi-real Maersk settings.
These methods supply partially filled InputData with itineraries, events and allotments.
"""

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023

import logging

from generation.input_data import InputData
from generation.random_container import RandomContainer
from generation.config import GenerationConfig
from generation.input_logic import fill_lease_cost
from generation.input_logic import compute_vessels_in_port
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
from generation.input_logic import apply_demand_drift


def process_itineraries(input_data: InputData, config: GenerationConfig, random_container: RandomContainer) -> None:
    """ Performs all the necessary activities to supply input_data with itineraries.
    Assumes that ports, vessels, nodes and arcs are already created.

    Args:
        input_data: Partially filled input data (with ports, vessels, nodes and arcs).
        config: The config describing generation.
        random_container: Container with pre-computed randomness.
    """
    fill_lease_cost(input_data, config, random_container)
    logging.info("Finished fill_lease_cost.")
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
    logging.info("Finished adjust_hiring_costs_by_geography.")
    compute_itinerary_costs(input_data, config, random_container)
    logging.info("Finished compute_itinerary_costs.")
    compute_itinerary_decline_costs(input_data, config, random_container)
    logging.info("Finished compute_itinerary_decline_costs.")
    compute_itinerary_structure(input_data, config, random_container)
    logging.info("Finished compute_itinerary_structure.")
    fill_itinerary_prepared_capacity(input_data, config, random_container)
    logging.info("Finished fill_itinerary_prepared_capacity.")
    fill_itinerary_show_rv(input_data, config, random_container)
    logging.info("Finished fill_itinerary_show_rv.")
    fill_itinerary_spot_return_price(input_data, config, random_container)
    logging.info("Finished fill_itinerary_spot_return_price.")
    logging.info("Finished process_itineraries.")


def process_allotments(input_data: InputData, config: GenerationConfig, random_container: RandomContainer) -> None:
    """ Generates allotments for input_data. Assumes that supplied InputData is already
    supplied with ports, vessels, arcs, nodes and itineraries.


    Args:
        input_data: Input data to get supplied with generated allotments.
        config: Config with generation parameters.
        random_container: Container with precomputed randomness.
    """
    fill_allotment_entries(input_data, config, random_container)
    logging.info("Finished fill_allotment_entries.")
    compute_allotment_entries_from_arc(input_data, config, random_container)
    logging.info("Finished compute_allotments_from_arc.")
    compute_allotment_entries_containing_arc(input_data, config, random_container)
    logging.info("Finished compute_allotments_containing_arc.")
    compute_allotment_entries_for_itinerary(input_data, config, random_container)
    logging.info("Finished compute_allotments_for_itinerary.")
    fill_allotments(input_data, config, random_container)
    logging.info("Finished fill_allotments.")
    compute_groups(input_data, config, random_container)
    logging.info("Finished compute_groups.")
    logging.info("Finished process_allotments.")


def process_events(input_data: InputData, config: GenerationConfig, random_container: RandomContainer) -> None:
    """ Generates events (pricing/cutoff/arrival) for the input data. Assumes that Input Data is already
    supplied with allotments, itineraries, ports, vessels, nodes, arcs, allotment entries.

    Args:
        input_data: Input Data to fill with events.
        config: Config with generation parameters.
        random_container: Container with precomputed randomness.
    """
    compute_events(input_data, config, random_container)
    logging.info("Finished compute_events.")
    if not config.USE_PRICING_STAGES:
        compute_pricing_event_durations(input_data, config, random_container)
        logging.info("Finished compute_event_durations.")
    fill_spot_market_demand(input_data, config, random_container)
    apply_demand_drift(input_data, config, random_container)
    logging.info("Finished fill_spot_market_demand.")
    logging.info("Finished process_events.")
