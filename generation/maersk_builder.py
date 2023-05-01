from typing import Dict
from typing import Any
from typing import Tuple
from typing import TextIO
from typing import List
from typing import Set
from typing import Optional

import logging
import copy
import datetime
from collections import Counter
from collections import defaultdict
from functools import reduce
from itertools import combinations
from itertools import chain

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
    """
    Attributes:
        config:
        crawled_data:
        vessel_ids:
        starting_point:
    """
    def __init__(self, config: GenerationConfig, crawled_data: CrawlData) -> None:
        """ Initializer method.


        """
        logging.info("MaerskDataGenerator: Initializing.")
        logging.info(f"Use Pricing Stages = {config.USE_PRICING_STAGES}.")
        self.config: GenerationConfig = config
        self.random_container: RandomContainer = RandomContainer(self.config)
        self.crawled_data: CrawlData = crawled_data
        self.vessel_ids: List[str] = list()
        self.starting_point: datetime = datetime.datetime(2025, 1, 1)

    def make_input_data(self) -> InputData:
        logging.info("Started make_input_data() in Maersk Data Generator.")
        input_data: InputData = InputData()
        self._process_vessels_nodes_ports(input_data)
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
        min_teu: int; max_teu: int
        min_teu, max_teu = int(1e6), 0
        vessel_id: str
        for vessel_id in self.crawled_data.dict_vessel_data:
            teu: Optional[int] = self.crawled_data.dict_vessel_data[vessel_id]["TEU (Nominal)"]
            if teu is not None:
                min_teu, max_teu = min(min_teu, teu), max(max_teu, teu)
        return min_teu, max_teu

    def _set_geo_type(self, port_name: str) -> int:
        return self.geo_by_realgeo[self.geodata[port_name]]

    def _compute_separation_score(self, input_data: InputData, candidate_map: List[int],
                                  pivot_lhs_geo: int, pivot_rhs_geo: int) -> int:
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

    def _calc_geotype_division(self, input_data: InputData) -> None:
        two_geo_count: int = 2
        max_geo_count: int = 6

        expected_geo_counts: List[int] = [two_geo_count, max_geo_count]
        cfg: GenerationConfig.PortGenerationConfig = self.config.port_config
        assert(cfg.GEOGRAPHY_COUNT in expected_geo_counts)

        self.geo_by_realgeo: List[Optional[int]] = list(range(max_geo_count))

        if cfg.GEOGRAPHY_COUNT == two_geo_count:
            all_geo_set: Set[int] = set(range(max_geo_count))
            opt_score: Optional[int] = None
            idx_pivot_lhs: int; idx_pivot_rhs: int; idx: int; entry: int
            for idx_pivot_lhs in range(max_geo_count):
                for idx_pivot_rhs in range(idx_pivot_lhs + 1, max_geo_count):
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

                        candidate_map = list(range(max_geo_count))
                        for idx, entry in enumerate(free_indices):
                            candidate_map[entry] = local_geo_map[idx]

                        score: int = self._compute_separation_score(
                            input_data, candidate_map, idx_pivot_lhs, idx_pivot_rhs)
                        if opt_score is None or score < opt_score:
                            opt_score, geo_by_realgeo = score, candidate_map

    def _fill_geography(self, input_data: InputData) -> None:
        self.geodata: Dict[str, int] = read_geodata("geography.txt")

        port: InputData.Port
        for port in input_data.array_ports:
            port.geography = self.geodata[port.name]

        self._calc_geotype_division(input_data)

        cfg: GenerationConfig.PortGenerationConfig = self.config.port_config
        input_data.geography_to_port = [list() for _ in range(cfg.GEOGRAPHY_COUNT)]

        for port in input_data.array_ports:
            port.geography = self._set_geo_type(port.name)
            input_data.geography_to_port[port.geography].append(port.id_)

        fill_spot_geography_coefficient(input_data, self.config, self.random_container)
        fill_allotment_geography_coefficient(input_data, self.config, self.random_container)
        logging.info(f"Finished fill_geography. Configured geography count = {cfg.GEOGRAPHY_COUNT}.")
        for geo_type, ports in enumerate(input_data.geography_to_port):
            logging.info(f"Number of ports with geo={geo_type} : {len(ports)}.")

    def _correct_schedule(self, raw_schedule: List[ScheduleEntry]) -> List[ScheduleEntry]:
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

    def _calc_starting_point(self, schedules_data:dict):
        self.starting_point = datetime.datetime(2025, 1, 1)
        delta = datetime.timedelta(self.config.event_config.DEPARTURE_SHIFT / 2)
        for vessel_id in self.vessel_ids:
            schedule = self.crawled_data.schedules_data[vessel_id]
            if len(schedule) > 1:
                self.starting_point = min(self.starting_point, schedule[0].departure - delta)

    def _prepare_port_stats(self):
        logging.info("Getting all possible ports.")

        self.all_vessel_names: Set[str] = set(self.crawled_data.dict_vessel_data.keys())
        self.all_possible_port_names: Set[str] = set()
        self.vessels_in_port: Dict[str, Set[str]] = defaultdict(set)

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
        self.port_frequencies: List[Tuple[str, int]] = list()
        port_name: str
        for port_name, vessel_set in self.vessels_in_port.items():
            self.port_frequencies.append((port_name, len(vessel_set)))
        self.port_frequencies.sort(key=lambda element: -element[1])

        logging.info("Selecting the most frequent ports.")
        self.ports_count: int = self.config.port_config.PORT_COUNT
        self.selected_port_names: List[str] = list()

        for idx_port in range(self.ports_count):
            self.selected_port_names.append(self.port_frequencies[idx_port][0])

    def _prepare_vessel_stats(self):
        logging.info("Selecting the most intersecting vessels. ")
        common_vessels_nested: List[Set[str]] = list()

        prev_vessel_set: Set[str] = self.all_vessel_names
        for idx_port, port_name in enumerate(self.selected_port_names):
            port_vessels_set: Set[str] = self.vessels_in_port[port_name]
            intersection: Set[str] = (prev_vessel_set & port_vessels_set)
            common_vessels_nested.append(intersection)
            prev_vessel_set = intersection

        self.vessels_count: int = self.config.vessel_config.VESSEL_COUNT
        self.selected_vessel_names: Set[str] = set()

        nested_vessels: Set[str]
        for nested_vessels in reversed(common_vessels_nested):
            entry: str
            for entry in nested_vessels:
                if len(self.selected_vessel_names) < self.vessels_count:
                    self.selected_vessel_names.add(entry)

        while len(self.selected_vessel_names) < self.vessels_count:
            other_vessels: Set[str] = self.all_vessel_names - self.selected_vessel_names
            if len(other_vessels) == 0:
                vessels_count = len(self.selected_vessel_names)
                break
            self.selected_vessel_names.add(str(np.random.choice(list(other_vessels))))

        logging.info("Getting all ports covered by selected vessels.")

        vessel2ports: Dict[str, Set[str]] = dict()
        all_covered_ports: Set[str] = set()

        vessel_name: str
        for vessel_name in self.selected_vessel_names:
            vessel_schedule: List[ScheduleEntry] = self.crawled_data.schedules_data[vessel_name]
            vessel_schedule = self._correct_schedule(vessel_schedule)
            ports_in_schedule: Set[str] = set(entry.port.lower() for entry in vessel_schedule)
            vessel2ports[vessel_name] = ports_in_schedule
            all_covered_ports |= ports_in_schedule

        logging.info("Mapping unselected ports to selected. ")
        self.vessel2mapped_schedule: Dict[str, List[ScheduleEntry]] = dict()
        self.port_conversion: Dict[str, str] = dict()
        for vessel_name in self.selected_vessel_names:
            vessel_schedule: List[ScheduleEntry] = self.crawled_data.schedules_data[vessel_name]
            mapped_schedule: List[ScheduleEntry] = copy.deepcopy(vessel_schedule)
            for entry in mapped_schedule:
                entry.port = entry.port.lower()
                if entry.port not in self.selected_port_names:
                    if entry.port not in self.port_conversion:
                        self.port_conversion[entry.port] = np.random.choice(list(self.selected_port_names))
                    entry.port = self.port_conversion[entry.port]
            mapped_schedule = self._correct_schedule(mapped_schedule)
            self.vessel2mapped_schedule[vessel_name] = mapped_schedule

    def _build_ports(self, input_data: InputData):
        logging.info("Building ports.")
        self.port_name2id: Dict[str, int] = dict()
        port_name: str
        for port_name in sorted(self.selected_port_names):
            port: InputData.Port = _generate_random_port(input_data, self.config, self.random_container)
            port.name = port_name
            register_port(input_data, self.config, self.random_container, port)
            self.port_name2id[port_name] = port.id_

    def _build_vessels(self, input_data: InputData):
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
            lhs_time: Optional[datetime.datetime] = None
            rhs_time: Optional[datetime.datetime] = None
            for index, entry in enumerate(schedule):
                port_name = entry.port.lower()
                if port_name not in self.port_name2id:
                    continue

                port_id = self.port_name2id[port_name]
                arrival_time = None
                departure_time = None

                initial_time = self.config.event_config.DEPARTURE_SHIFT
                if index != 0:
                    # arrival node
                    arrival_time = initial_time + float(
                        (entry.arrival - self.starting_point).total_seconds()) / SECONDS_IN_DAY
                    rhs_time = entry.arrival

                    to_node: InputData.Node = InputData.Node(port_id, arrival_time, InputData.NodeType.arrival)
                    register_node(input_data, self.config, self.random_container, to_node)
                    path_nodes.append(to_node)
                if index + 1 != last_schedule_index:
                    # departure node
                    departure_time = initial_time + float(
                        (entry.departure - self.starting_point).total_seconds()) / SECONDS_IN_DAY
                    lhs_time = entry.departure if lhs_time is None else lhs_time
                    from_node: InputData.Node = InputData.Node(port_id, departure_time, InputData.NodeType.departure)
                    register_node(input_data, self.config, self.random_container, from_node)
                    path_nodes.append(from_node)
                vessel.way.append(port_id)

            for index in range(1, len(path_nodes)):
                assert(path_nodes[index - 1].real_time <= path_nodes[index].real_time)

            print ("end_time: {}, begin_time: {}".format(rhs_time, lhs_time))
            assert (float((rhs_time - lhs_time).total_seconds()) / SECONDS_IN_DAY < self.config.event_config.TIME_MAX)

            register_vessel(input_data, self.config, self.random_container, vessel)
            # build vessel-path from nodes
            arc_array = make_arcs_from_nodes(path_nodes, vessel.id_)
            path = InputData.VesselPath(arc_array, vessel.id_)
            register_path(input_data, self.config, self.random_container, path)
            logging.info(f"Registered vessel {vessel.id_} with path = {path}")

    def _process_vessels_nodes_ports(self, input_data: InputData):
        self._prepare_port_stats()
        self._prepare_vessel_stats()
        self._calc_starting_point(self.crawled_data.schedules_data)
        self._build_ports(input_data)
        self._build_vessels(input_data)
