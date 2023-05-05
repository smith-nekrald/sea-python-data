""" API responsible for Maersk-specific test dataset generation. """

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2023

from typing import Dict
from typing import Any
from typing import Tuple
from typing import TextIO
from typing import List
from typing import Set
from typing import Optional

import logging
import pathlib
import copy
import os
from collections import defaultdict
from itertools import combinations
from itertools import chain
from datetime import datetime
from datetime import timedelta

import numpy as np

from crawl.maersk_data import CrawlData
from crawl.maersk_data import ScheduleEntry
from generation.input_data import InputData
from generation.random_container import RandomContainer
from generation.config import GenerationConfig
from generation.input_logic import fill_spot_geography_coefficient
from generation.input_logic import fill_allotment_geography_coefficient
from generation.input_logic import _generate_random_port
from generation.input_logic import register_vessel
from generation.input_logic import register_port
from generation.input_logic import register_node
from generation.input_logic import register_path
from generation.input_logic import make_arcs_from_nodes
from generation.common_builder import process_itineraries
from generation.common_builder import process_events
from generation.common_builder import process_allotments


def read_geodata(file_name: str) -> Dict[str, int]:
    """ Reads geographical data from file.

    Arguments:
        file_name: The file with geographical information.

    Returns:
        Dictionary mapping port name to the geographical continent.
    """
    port2geo: Dict[str, int] = dict()
    file_geo: TextIO
    with open(file_name, "r") as file_geo:
        count: int = int(file_geo.readline().strip())
        idx: int
        for idx in range(count):
            line: List[str] = file_geo.readline().strip().split('\t')
            port2geo[line[0].lower()] = int(line[1]) - 1
    return port2geo


class MaerskDataGenerator:
    """  Entity responsible for generating datasets from Maersk-crawled data.

    Attributes:
        config: Generation configuration.
        random_container: Container with all pre-configured relevant randomness.
        crawled_data: Crawled data from Maersk website.
        starting_point: The pivot datetime to count indexation from.
        geo_data: The structure to map port name to original geography continent index.
        all_vessel_names: All available vessel names in the data.
        all_posssible_port_names: All available port names in the data.
        vessels_in_port: Maps port name to the list with names of all vessels that visit this particular port.
        real_to_test_geo: Maps original mined geography into the geography index used in the experiment. This
            is required when original amount of geographies (continents) is 6, but in configuration, only two
            different geographies are allowed.
        selected_port_names: The list of the names relevant to the selected ports.
        selected_vessel_names: The set of vessel names relevant to the subset of the selected vessels.
        vessel2mapped_schedule: Maps vessel name to the schedule, where all ports outside the selected_port_names
            are replaced with some ports within selected_port_names.
        port_conversion: Maps port names outside the selected_port_names to the port names inside selected_port_names.
        port_name2id: Maps port name to the internal indexation.
        continent_order: The order of continents subject to port-vessel frequency.
    """
    def __init__(self, config: GenerationConfig, crawled_data: CrawlData) -> None:
        """ Initializer method.

        Arguments:
            config: Generation configuration.
            crawled_data: The data crawled from Maersk website.
        """
        logging.info("MaerskDataGenerator: Initializing.")
        logging.info(f"Use Pricing Stages = {config.USE_PRICING_STAGES}.")
        self.config: GenerationConfig = config
        self.random_container: RandomContainer = RandomContainer(self.config)
        self.crawled_data: CrawlData = crawled_data
        self.starting_point: Optional[datetime] = None
        geography_file_folder: str = str(pathlib.Path(__file__).parent.parent)
        self.geo_data: Dict[str, int] = read_geodata(os.path.join(geography_file_folder, "geography.txt"))
        self.all_vessel_names: Set[str] = set()
        self.all_possible_port_names: Set[str] = set()
        self.vessels_in_port: Dict[str, Set[str]] = defaultdict(set)
        self.real_to_test_geo: List[Optional[int]] = list()
        self.selected_port_names: List[str] = list()
        self.selected_vessel_names: Set[str] = set()
        self.vessel2mapped_schedule: Dict[str, List[ScheduleEntry]] = dict()
        self.port_conversion: Dict[str, str] = dict()
        self.port_name2id: Dict[str, int] = dict()
        self.continent_order: List[int] = list()

    def make_input_data(self) -> InputData:
        """ Creates input data.

        Returns:
            The freshly created input data.
        """
        logging.info("Started make_input_data() in Maersk Data Generator.")
        input_data: InputData = InputData()
        self._process_ports_vessels_nodes_arcs_paths(input_data)
        self._fill_geography(input_data)

        process_itineraries(input_data, self.config, self.random_container)
        process_allotments(input_data, self.config, self.random_container)
        process_events(input_data, self.config, self.random_container)

        logging.info("Maersk Input Data is ready.")
        logging.info(f"Number of Ports: {len(input_data.array_ports)}.")
        logging.info(f"Number of Vessels: {len(input_data.array_vessels)}.")
        logging.info(f"Number of Nodes: {len(input_data.array_nodes)}.")
        logging.info(f"Number of Arcs: {len(input_data.array_arcs)}.")
        logging.info(f"Number of Itineraries: {len(input_data.array_itineraries)}.")
        logging.info(f"Number of Allotment entries: {len(input_data.array_allotment_entries)}.")
        logging.info(f"Number of Allotments: {len(input_data.array_allotments)}.")
        logging.info(f"Number of Events: {len(input_data.array_events)}.")
        logging.info(f"Lease Cost: {input_data.lease_cost}.")
        return input_data

    def _get_teu_bounds(self) -> Tuple[int, int]:
        """ Retrieves the TEU range from the crawled dataset.

        Returns:
            Tuple with minimal TEU capacity and maximal TEU capacity
                in the crawled dataset.
        """
        min_teu: Optional[int]; max_teu: Optional[int]
        min_teu, max_teu = None, None
        vessel_id: str
        for vessel_id in self.crawled_data.dict_vessel_data:
            teu: Optional[int] = self.crawled_data.dict_vessel_data[vessel_id]["TEU (Nominal)"]
            if min_teu is None:
                min_teu = teu
            if max_teu is None:
                max_teu = teu
            if teu is not None:
                min_teu, max_teu = min(min_teu, teu), max(max_teu, teu)
        assert min_teu is not None
        assert max_teu is not None
        return min_teu, max_teu

    def _get_geography_type(self, port_name: str) -> int:
        """ Retrieve dataset-specific geography type by port name.

        Arguments:
            port_name: The name of the port to process.

        Returns:
            The geography index which can get written into the created test dataset.
        """
        return self.real_to_test_geo[self.geo_data[port_name]]

    def _compute_separation_score(self, input_data: InputData, candidate_map: List[int],
                                  pivot_lhs_geo: int, pivot_rhs_geo: int) -> int:
        """ Computes the separation score. This score is needed to select the optimal
        geography conversion map.

        Arguments:
            input_data: The generated-in-progress input data.
            candidate_map: The conversion map to evaluate.
            pivot_lhs_geo: One of the two pivoting geographies (which are not mapped).
            pivot_rhs_geo: The other of the two pivoting geographies (which are not mapped).

        Returns:
            The computed separation score.
        """
        element: int
        for element in candidate_map:
            assert element in {pivot_lhs_geo, pivot_rhs_geo}
        count_diff: int = 0
        port: InputData.Port
        for port in input_data.array_ports:
            original_geo: int = port.geography
            mapped_geo: int = candidate_map[original_geo]
            if mapped_geo == pivot_lhs_geo:
                count_diff -= 1
            elif mapped_geo == pivot_rhs_geo:
                count_diff += 1
            else:
                assert ValueError("Mapped into an unexpected value.")
        return abs(count_diff)

    def _precompute_geography_type_separation(self, input_data: InputData) -> None:
        """ Finds optimal geography type mapping. If not all continents are available,
        computes the optimal mapping that minimizes separation score.

        Arguments:
            input_data: The generated-in-progress input data.
        """

        # Only two or six geographies are supported.
        two_geo_count: int = 2
        max_geo_count: int = 6
        expected_geo_counts: List[int] = [two_geo_count, max_geo_count]
        cfg: GenerationConfig.PortGenerationConfig = self.config.port_config
        assert(cfg.GEOGRAPHY_COUNT in expected_geo_counts)

        # This is how the division looks if to set geographies to the original configuration.
        self.real_to_test_geo: List[Optional[int]] = list(range(max_geo_count))

        # If only two geographies are to keep, one needs to decide on the right map from original
        # geographies to targets. Here the program tries to find the split s.t. the amounts of ports
        # in both new geographies are approximately the same.
        if cfg.GEOGRAPHY_COUNT == two_geo_count:
            all_geo_set: Set[int] = set(range(max_geo_count))
            opt_score: Optional[int] = None
            opt_map: List[Optional[int]] = list(range(max_geo_count))

            # Iterate through two pivot geographies, which are to keep the way they originally are.
            # Then try to map the rest geographies in all possible ways. The mapping with the best
            # score is the final mapping.
            idx: int; entry: int
            idx_pivot_lhs: int = self.continent_order[0]
            idx_pivot_rhs: int = self.continent_order[1]

            free_indices: List[int] = list(all_geo_set - {idx_pivot_rhs, idx_pivot_lhs})
            value_list: List[int] = list(range(len(free_indices)))
            # Creates iterable over all subsets from value_list.
            switch_iterable: Any = chain.from_iterable(
                combinations(value_list, idx) for idx in range(len(value_list) + 1))

            # Iterates over each subset, which is switch_tuple.
            switch_tuple: Any
            for switch_tuple in switch_iterable:
                local_geo_map = [idx_pivot_rhs] * len(free_indices)
                item: int
                for item in switch_tuple:
                    local_geo_map[item] = idx_pivot_rhs

                candidate_map: List[int] = list(range(max_geo_count))
                for idx, entry in enumerate(free_indices):
                    candidate_map[entry] = local_geo_map[idx]

                score: int = self._compute_separation_score(
                    input_data, candidate_map, idx_pivot_lhs, idx_pivot_rhs)
                if opt_score is None or score < opt_score:
                    opt_score, opt_map = score, candidate_map

            # Now convert mapping into opt_lhs and opt_rhs to map
            # into 0 and 1, since only two geographies are considered.
            src_idx: int
            for src_idx in range(max_geo_count):
                opt_dst: int = opt_map[src_idx]
                if opt_dst == idx_pivot_lhs:
                    opt_dst = 0
                elif opt_dst == idx_pivot_rhs:
                    opt_dst = 1
                else:
                    raise ValueError("Incorrect map!")
                self.real_to_test_geo[src_idx] = opt_dst

    def _fill_geography(self, input_data: InputData) -> None:
        """ Fills geography in the freshly generated-in-progress input data.

        Arguments:
            input_data: The generated-in-progress input data.
        """

        port: InputData.Port
        for port in input_data.array_ports:
            port.geography = self.geo_data[port.name]

        self._precompute_geography_type_separation(input_data)

        cfg: GenerationConfig.PortGenerationConfig = self.config.port_config
        geo_type: int
        input_data.geography_to_port = [list() for geo_type in range(cfg.GEOGRAPHY_COUNT)]

        port: InputData.Port
        for port in input_data.array_ports:
            port.geography = self._get_geography_type(port.name)
            input_data.geography_to_port[port.geography].append(port.id_)

        fill_spot_geography_coefficient(input_data, self.config, self.random_container)
        fill_allotment_geography_coefficient(input_data, self.config, self.random_container)
        logging.info(f"Finished fill_geography. Configured geography count = {cfg.GEOGRAPHY_COUNT}.")

        ports: List[int]; geo_type: int
        for geo_type, ports in enumerate(input_data.geography_to_port):
            logging.info(f"Number of ports with geo={geo_type} : {len(ports)}.")

    def _correct_schedule(self, raw_schedule: List[ScheduleEntry]) -> List[ScheduleEntry]:
        """ Corrects vessel schedule, in case some problems have appeared inside.

        Arguments:
            raw_schedule: The schedule to check or fix.

        Returns:
            Fixed and correct schedule.
        """
        raw_schedule = sorted(raw_schedule, key=lambda entry: entry.arrival)
        fixed_schedule: List[ScheduleEntry] = list()
        item: ScheduleEntry
        for item in raw_schedule:
            item_problem: bool = item.departure < item.arrival
            sequence_problem: bool = (len(fixed_schedule) > 0 and item.arrival <= fixed_schedule[-1].departure)
            repeat_problem: bool = (len(fixed_schedule) > 0 and item.port == fixed_schedule[-1].port)
            if item_problem or sequence_problem or repeat_problem:
                continue
            fixed_schedule.append(item)
        return fixed_schedule

    def _calculate_starting_point(self) -> None:
        """ Calculates starting point datetime, which helps to provide input data with relevant indexation. """
        self.starting_point = datetime(2025, 1, 1)  # A date in the future, s.t. min operator works.
        pricing_segment: timedelta = timedelta(
            self.config.event_config.START_PRICING_SHIFT + 1 + self.config.event_config.CUTOFF_SHIFT + 1)
        vessel_id: str
        for vessel_id in self.all_vessel_names:
            schedule: List[ScheduleEntry] = self.crawled_data.schedules_data[vessel_id]
            entry: ScheduleEntry
            for entry in schedule:
                self.starting_point = min(self.starting_point, entry.departure - pricing_segment)

    def _prepare_port_stats(self) -> None:
        """ Prepares port-related statistics from crawled data. More precisely, gets all possible ports,
        computes port frequencies and selects the most frequent ports. Initializes the following class
        attributes: all_vessel_names, all_possible_port_names, vessels_in_port,
        selected_port_names.
        """
        logging.info("Getting all possible ports.")

        self.all_vessel_names = set(self.crawled_data.dict_vessel_data.keys())
        self.all_possible_port_names = set()
        self.vessels_in_port = defaultdict(set)

        vessel_name: str
        for vessel_name in self.all_vessel_names:
            vessel_schedule: List[ScheduleEntry] = self.crawled_data.schedules_data[vessel_name]
            correct_schedule: List[ScheduleEntry] = self._correct_schedule(vessel_schedule)
            self.crawled_data.schedules_data[vessel_name] = correct_schedule
            entry: ScheduleEntry
            for entry in correct_schedule:
                self.all_possible_port_names.add(entry.port.lower())
                self.vessels_in_port[entry.port.lower()].add(vessel_name)

        logging.info("Computing port frequencies.")
        port_frequencies = list()
        port_name: str; vessel_set: Set[str]
        for port_name, vessel_set in self.vessels_in_port.items():
            port_frequencies.append((port_name, len(vessel_set)))
        port_frequencies.sort(key=lambda element: element[1])

        logging.info("Computing most frequent by geography.")
        geo2frequent: Dict[int, List[str]] = defaultdict(list)
        self.continent_order: List[int] = list()
        for port_name in port_frequencies:
            port_continent = self.geo_data[port_name[0]]
            if port_continent not in self.continent_order:
                self.continent_order.append(port_continent)
            geo2frequent[port_continent].append(port_name)

        logging.info("Selecting the most frequent ports.")
        cfg: GenerationConfig.PortGenerationConfig = self.config.port_config
        geo_cnt: int = cfg.GEOGRAPHY_COUNT

        ports_count: int = self.config.port_config.PORT_COUNT
        ports_count = min(ports_count, len(self.all_possible_port_names))

        self.selected_port_names = list()
        while len(self.selected_port_names) < ports_count:
            init_index: int
            for init_index in range(geo_cnt):
                frequent_list = list()
                order_index: int = init_index
                while len(frequent_list) == 0:
                    if order_index >= len(self.continent_order):
                        break
                    continent_index = self.continent_order[order_index]
                    frequent_list = geo2frequent[continent_index]
                    order_index += 1
                if len(frequent_list) != 0:
                    most_frequent = frequent_list.pop()[0]
                    self.selected_port_names.append(most_frequent)

    def _prepare_vessel_stats(self) -> None:
        """ Prepares vessel-related stats from the crawled data. More precisely,
        selects the most repeated vessels for the selected ports, finds all ports
        covered by the selected vessels, and maps unselected ports to selected.
        Initializes the following class attributes: selected_vessel_names,
        vessel2mapped_schedule, port_conversion.
        """
        logging.info("Selecting the most intersecting vessels. ")
        common_vessels_nested: List[Set[str]] = list()

        prev_vessel_set: Set[str] = self.all_vessel_names
        port_name: str
        for port_name in self.selected_port_names:
            port_vessels_set: Set[str] = self.vessels_in_port[port_name]
            intersection: Set[str] = (prev_vessel_set & port_vessels_set)
            common_vessels_nested.append(intersection)
            prev_vessel_set = intersection

        vessels_count: int = self.config.vessel_config.VESSEL_COUNT
        self.selected_vessel_names = set()

        nested_vessels: Set[str]
        for nested_vessels in reversed(common_vessels_nested):
            entry_name: str
            for entry_name in nested_vessels:
                if len(self.selected_vessel_names) < vessels_count:
                    self.selected_vessel_names.add(entry_name)

        while len(self.selected_vessel_names) < vessels_count:
            other_vessels: Set[str] = self.all_vessel_names - self.selected_vessel_names
            if len(other_vessels) == 0:
                vessels_count = len(self.selected_vessel_names)
                break
            self.selected_vessel_names.add(str(np.random.choice(list(other_vessels))))

        logging.info(f"Final vessel count = {vessels_count}.")
        logging.info("Getting all ports covered by selected vessels.")

        vessel2ports: Dict[str, Set[str]] = dict()
        all_covered_ports: Set[str] = set()

        vessel_name: str; entry: ScheduleEntry
        for vessel_name in self.selected_vessel_names:
            vessel_schedule: List[ScheduleEntry] = self.crawled_data.schedules_data[vessel_name]
            vessel_schedule = self._correct_schedule(vessel_schedule)
            ports_in_schedule: Set[str] = set(entry.port.lower() for entry in vessel_schedule)
            vessel2ports[vessel_name] = ports_in_schedule
            all_covered_ports |= ports_in_schedule

        logging.info("Mapping unselected ports to selected. ")
        self.vessel2mapped_schedule = dict()
        self.port_conversion = dict()
        for vessel_name in self.selected_vessel_names:
            vessel_schedule: List[ScheduleEntry] = self.crawled_data.schedules_data[vessel_name]
            mapped_schedule: List[ScheduleEntry] = copy.deepcopy(vessel_schedule)
            entry: ScheduleEntry
            for entry in mapped_schedule:
                entry.port = entry.port.lower()
                if entry.port not in self.selected_port_names:
                    if entry.port not in self.port_conversion:
                        self.port_conversion[entry.port] = np.random.choice(list(self.selected_port_names))
                    entry.port = self.port_conversion[entry.port]
            mapped_schedule = self._correct_schedule(mapped_schedule)
            self.vessel2mapped_schedule[vessel_name] = mapped_schedule

    def _build_ports(self, input_data: InputData) -> None:
        """Provides input data with ports.

        Arguments:
            input_data: The created-in-progress input data to fill with ports.
        """
        logging.info("Building ports.")
        self.port_name2id = dict()
        port_name: str
        for port_name in sorted(self.selected_port_names):
            port: InputData.Port = _generate_random_port(input_data, self.config, self.random_container)
            port.name = port_name
            register_port(input_data, self.config, self.random_container, port)
            self.port_name2id[port_name] = port.id_

    def _build_vessels_nodes_arcs_paths(self, input_data: InputData) -> None:
        """ Provides input data with vessels, nodes, arcs and paths.

        Arguments:
            input_data: The created-in-progress input data to fill with vessels, nodes, arcs and paths.
        """
        logging.info("Building vessels. ")
        SECONDS_IN_DAY: int = 60 * 60 * 24
        min_teu: int; max_teu: int
        min_teu, max_teu = self._get_teu_bounds()

        vessel_name: str
        for vessel_name in self.selected_vessel_names:
            teu: int = self.crawled_data.dict_vessel_data[vessel_name]["TEU (Nominal)"]
            vessel: InputData.VesselData = InputData.VesselData()
            vessel.speed_avg = self.random_container.vessel_rv_container.speed_rv.generate()
            vessel.capacity = teu if teu is not None else np.random.randint(min_teu, max_teu + 1)
            vessel.way = list()
            path_nodes: List[InputData.Node] = list()

            schedule: List[ScheduleEntry] = self.vessel2mapped_schedule[vessel_name]
            last_schedule_index: int = len(schedule)
            lhs_time: Optional[datetime] = None
            rhs_time: Optional[datetime] = None

            index: int; entry: ScheduleEntry
            for index, entry in enumerate(schedule):
                port_name: str = entry.port.lower()
                if port_name not in self.port_name2id:
                    raise ValueError("Unknown port!")

                port_id: int = self.port_name2id[port_name]
                arrival_time: Optional[float] = None
                departure_time: Optional[float] = None

                if index != 0:
                    # Processing the arrival node
                    arrival_time = float((entry.arrival - self.starting_point).total_seconds()) / SECONDS_IN_DAY
                    rhs_time = entry.arrival
                    to_node: InputData.Node = InputData.Node(port_id, arrival_time, InputData.NodeType.arrival)
                    register_node(input_data, self.config, self.random_container, to_node)
                    path_nodes.append(to_node)
                if index + 1 != last_schedule_index:
                    # Processing the departure node.
                    departure_time = float((entry.departure - self.starting_point).total_seconds()) / SECONDS_IN_DAY
                    lhs_time = entry.departure if lhs_time is None else lhs_time
                    from_node: InputData.Node = InputData.Node(port_id, departure_time, InputData.NodeType.departure)
                    register_node(input_data, self.config, self.random_container, from_node)
                    path_nodes.append(from_node)
                vessel.way.append(port_id)

            index: int
            for index in range(1, len(path_nodes)):
                assert(path_nodes[index - 1].real_time <= path_nodes[index].real_time)
            logging.info(f"Vessel {vessel_name}. Final datetime: {rhs_time}, Starting datetime: {lhs_time}")
            assert(float((rhs_time - lhs_time).total_seconds()) / SECONDS_IN_DAY < self.config.event_config.TIME_MAX)
            register_vessel(input_data, self.config, self.random_container, vessel)

            # Building vessel path from nodes.
            arc_array: List[InputData.Arc] = make_arcs_from_nodes(path_nodes, vessel.id_)
            path: InputData.VesselPath = InputData.VesselPath(arc_array, vessel.id_)
            register_path(input_data, self.config, self.random_container, path)
            logging.info(f"Registered vessel {vessel.id_} with path = {path}")

    def _process_ports_vessels_nodes_arcs_paths(self, input_data: InputData) -> None:
        """ Fills input data with ports, vessels, nodes, arcs and paths.

        Arguments:
            input_data: The generated-in-progress input data to fill with ports, vessels, nodes, arcs and paths.
        """
        self._prepare_port_stats()
        self._prepare_vessel_stats()
        self._calculate_starting_point()
        self._build_ports(input_data)
        self._build_vessels_nodes_arcs_paths(input_data)
