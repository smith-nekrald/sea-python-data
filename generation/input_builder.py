from collections import Counter
from functools import reduce
from itertools import combinations, chain

from crawl.crawl import crawl_main

from generation.input_data import InputData
from generation.random_container import RandomContainer
from generation.config import GenerationConfig
from generation.input_logic import (
    fill_lease_cost, compute_distance_matrix, fill_port_array,
    fill_geography_and_coordinates, fill_spot_geography_coefficient,
    fill_allotment_geography_coefficient, fill_vessel_data_array,
    compute_vessels_in_port, fill_schedules, compute_node_structure,
    compute_arc_structure, compute_itineraries, compute_arc_costs,
    adjust_hiring_costs_by_geography,
    compute_itinerary_costs, compute_itinerary_structure,
    fill_itinerary_prepared_capacity, fill_allotments, compute_groups,
    compute_allotment_entries_containing_arc, fill_itinerary_show_rv,
    fill_allotment_entries, compute_allotment_entries_from_arc,
    compute_allotment_entries_for_itinerary, compute_events,
    compute_itinerary_decline_costs, compute_pricing_event_durations,
    fill_spot_market_demand, fill_itinerary_spot_return_price,
    fill_schedules_cycles_debug,
    _generate_random_port,
    register_vessel, register_port, register_node, register_path,
    make_arcs_from_nodes)
from crawl.maersk_data import CrawlData, ScheduleEntry


def generate_input_data(config: GenerationConfig) -> InputData:
    if config.USE_INPUT_MAERSK:
        crawled_data = crawl_main()
        return generate_input_by_maersk_site(config, crawled_data)
    elif config.USE_INPUT_SIMPLE_CYCLES:
        return generate_debug_intersected_cycles_input(config, config.SIMPLE_CYCLE_COUNT)
    else:
        return generate_artificial_input(config)


def generate_debug_intersected_cycles_input(
        config: GenerationConfig, cycle_count) -> InputData:
    input_data = InputData()
    random_container = RandomContainer(config)
    process_ports_and_vessels_random(input_data, config, random_container)
    process_schedules_cycles_debug(input_data, config, random_container, cycle_count)
    process_itineraries(input_data, config, random_container)
    process_allotments(input_data, config, random_container)
    process_events(input_data, config, random_container)
    return input_data


def generate_artificial_input(config: GenerationConfig) -> InputData:
    print("Entered InputBuilder.generate_artificial_input")
    input_data = InputData()
    random_container = RandomContainer(config)
    process_ports_and_vessels_random(input_data, config, random_container)
    process_schedules_random(input_data, config, random_container)
    process_itineraries(input_data, config, random_container)
    process_allotments(input_data, config, random_container)
    process_events(input_data, config, random_container)
    return input_data


def generate_input_by_maersk_site(
        config: GenerationConfig,
        crawled_data: CrawlData):
    print("Entered InputBuilder.generate_input_by_maersk_site")
    generator = MaerskDataGenerator(config, crawled_data)
    input_data = generator.make_input_data()
    return input_data
    random_container = RandomContainer(config)
    process_ports_and_vessels_crawled(input_data, config, random_container, crawled_data)
    process_schedules_crawled(input_data, config, random_container, crawled_data)
    process_itineraries(input_data, config, random_container)
    process_allotments(input_data, config, random_container)
    process_events(input_data, config, random_container)
    return input_data


def process_ports_and_vessels_random(
        input_data: InputData, config: GenerationConfig, random_container: RandomContainer):
    fill_port_array(input_data, config, random_container)
    print("Finished fill_port_array.")
    fill_geography_and_coordinates(input_data, config, random_container)
    print("Finished fill_geography_uniform.")
    compute_distance_matrix(input_data, config, random_container)
    print("Finished compute_distance_matrix")
    fill_spot_geography_coefficient(input_data, config, random_container)
    print("Finished fill_spot_geography_coefficient.")
    fill_allotment_geography_coefficient(input_data, config, random_container)
    print("Finished fill_allotment_geography_coefficient.")
    fill_vessel_data_array(input_data, config, random_container)
    print("Finished fill_vessel_data_array.")
    print("Finished process_ports_and_vessels_random")


def process_ports_and_vessels_crawled(
        input_data: InputData, config: GenerationConfig,
        random_container: RandomContainer, crawled_data: CrawlData):
    raise NotImplementedError("process_ports_and_vessels_crawled")

    print("Finished process_ports_and_vessels_crawled")


def process_schedules_random(
        input_data: InputData, config: GenerationConfig, random_container: RandomContainer):
    fill_schedules(input_data, config, random_container)
    print("Finished fill_schedules.")
    print("Finished process_schedules_random")


# TODO: nekrald@gmail.com
# Implement it.
def process_schedules_crawled(
        input_data: InputData, config: GenerationConfig,
        random_container: RandomContainer, crawled_data: CrawlData):
    raise NotImplementedError("process_schedules_crawled")
    print("Finished process_schedules_crawled")


def process_schedules_cycles_debug(input_data: InputData, config: GenerationConfig,
                                   random_container: RandomContainer, cycle_count: int):

    fill_schedules_cycles_debug(input_data, config, random_container, cycle_count)
    print("Finished fill_schedules_cycle_debug")
    print("Finished process_schedules_cycles_debug")


def process_itineraries(
        input_data: InputData, config: GenerationConfig, random_container: RandomContainer):
    fill_lease_cost(input_data, config, random_container)
    print("Finished fill_lease_cost")
    compute_vessels_in_port(input_data, config, random_container)
    print("Finished compute_vessels_in_port.")
    compute_node_structure(input_data, config, random_container)
    print("Finished compute_node_structure.")
    compute_arc_structure(input_data, config, random_container)
    print("Finished compute_arc_structure.")
    compute_itineraries(input_data, config, random_container)
    print("Finished compute_itineraries.")
    compute_arc_costs(input_data, config, random_container)
    print("Finished compute_arc_costs.")
    adjust_hiring_costs_by_geography(input_data, config, random_container)
    print("Finished adjust_hiring_costs_by_geography")
    compute_itinerary_costs(input_data, config, random_container)
    print("Finished compute_itinerary_costs.")
    compute_itinerary_decline_costs(input_data, config, random_container)
    print("Finished compute_itinerary_decline_costs")
    compute_itinerary_structure(input_data, config, random_container)
    print("Finished compute_itinerary_structure")
    fill_itinerary_prepared_capacity(input_data, config, random_container)
    print("Finished fill_itinerary_prepared_capacity.")
    fill_itinerary_show_rv(input_data, config, random_container)
    print("Finished fill_itinerary_show_rv.")
    fill_itinerary_spot_return_price(input_data, config, random_container)
    print("Finished fill_itinerary_spot_return_price")

    print("Finished process_itineraries.")


def process_allotments(
        input_data: InputData, config: GenerationConfig, random_container: RandomContainer):
    fill_allotment_entries(input_data, config, random_container)
    print("Finished fill_allotment_entries.")
    compute_allotment_entries_from_arc(input_data, config, random_container)
    print("Finished compute_allotments_from_arc.")
    compute_allotment_entries_containing_arc(input_data, config, random_container)
    print("Finished compute_allotments_containing_arc.")
    compute_allotment_entries_for_itinerary(input_data, config, random_container)
    print("Finished compute_allotments_for_itinerary.")
    fill_allotments(input_data, config, random_container)
    print("Finished fill_allotments")
    compute_groups(input_data, config, random_container)
    print("Finished compute_groups")
    print("Finished process_allotments.")


def process_events(
        input_data: InputData, config: GenerationConfig, random_container: RandomContainer):
    compute_events(input_data, config, random_container)
    print("Finished compute_events.")
    if not config.USE_PRICING_STAGES:
        compute_pricing_event_durations(input_data, config, random_container)
        print("Finished compute_event_durations.")
    fill_spot_market_demand(input_data, config, random_container)
    print("Finished fill_spot_market_demand")
    print("Finished process_events.")

################################# MAERSK ##############################################

def read_geodata(filename):
    port2geo = {}
    with open(filename, "r") as f:
        count = int(f.readline().strip())
        for i in range(count):
            l = f.readline().strip().split('\t')
            port2geo[l[0].lower()] = int(l[1]) - 1
    return port2geo

import numpy as np
import datetime


SECONDS_IN_DAY = 3600 * 24

class MaerskDataGenerator:
    def __init__(self, config: GenerationConfig, crawled_data: CrawlData):
        self.config = config
        print ("USE PRICING STAGES: ", config.USE_PRICING_STAGES)
        self.random_container = RandomContainer(self.config)
        self.crawled_data = crawled_data

    def make_input_data(self):
        input_data = InputData()
        config = self.config.event_config
        self.__process_vessels_nodes_ports(input_data)
        self.__fill_geography(input_data)
        self.__process_itineraries(input_data)
        self.__process_allotments(input_data)
        self.__process_events(input_data)
        print ("ports: ", len(input_data.array_ports))
        print ("vessels: ", len(input_data.array_vessels))
        print ("nodes: ", len(input_data.array_nodes))
        print ("arcs: ", len(input_data.array_arcs))
        print ("itineraries: ", len(input_data.array_itineraries))
        print ("allotment entries: ", len(input_data.array_allotment_entries))
        print ("allotments: ", len(input_data.array_allotments))
        print ("events: ", len(input_data.array_events))
        print ("lease cost: ", input_data.lease_cost)
        return input_data

    def __get_teu_bounds(self):
        min_teu, max_teu = 1e6, 0
        for vessel_id in self.crawled_data.dict_vessel_data:
            teu = self.crawled_data.dict_vessel_data[vessel_id]["TEU (Nominal)"]
            if teu is not None:
                min_teu, max_teu = min(min_teu, teu), max(max_teu, teu)
        return min_teu, max_teu

    def __calc_geotype(self, port_name):
        return self.geo_by_realgeo[self.geodata[port_name]]

    def __calc_geotype_division(self, input_data: InputData):
        cfg = self.config.port_config
        assert(cfg.GEOGRAPHY_COUNT == 2 or cfg.GEOGRAPHY_COUNT == 6)


        if cfg.GEOGRAPHY_COUNT == 6:
            self.geo_by_realgeo = [0, 1, 2, 3, 4, 5]
            return

        self.geo_by_realgeo = [0] * 6

        geo_counter = Counter(map(lambda x: x.geography, input_data.array_ports))

        s = range(6)
        count_sum = sum(geo_counter.values())

        subsets = chain.from_iterable(combinations(geo_counter.items(), r) for r in range(1, len(geo_counter)))

        subsets = [subset for subset in subsets]

        best_subset = min(subsets, key=lambda subset: abs(2 * reduce(lambda x, y: (x[0], x[1]+y[1]), subset)[1] - count_sum))
        for entry in best_subset:
            self.geo_by_realgeo[entry[0]] = 1

    def __fill_geography(self, input_data: InputData):
        self.geodata = read_geodata("geography.txt")
        for port in input_data.array_ports:
            port.geography = self.geodata[port.name]

        self.__calc_geotype_division(input_data)

        cfg = self.config.port_config
        input_data.geography_to_port = [[] for _ in range(cfg.GEOGRAPHY_COUNT)]
        for port in input_data.array_ports:
            port.geography = self.__calc_geotype(port.name)
            input_data.geography_to_port[port.geography].append(port.id_)
        fill_spot_geography_coefficient(input_data, self.config, self.random_container)
        fill_allotment_geography_coefficient(input_data, self.config, self.random_container)
        print ("fill_geography, geography_count =", cfg.GEOGRAPHY_COUNT)
        for type, ports in enumerate(input_data.geography_to_port):
            print ("ports with geo={} : {}".format(type, len(ports)))

    def __correct_schedule(self, schedule: ScheduleEntry):
        entries = []
        empty = True
        for entry in schedule:
            if entry.departure < entry.arrival:
                continue
            if not empty and entries[-1].departure >= entry.arrival:
                continue
            entries.append(entry)
            empty = False
        return entries

    def __calc_starting_point(self, schedules_data:dict):
        self.STARTING_POINT = datetime.datetime(2018,1,1)
        delta = datetime.timedelta(self.config.event_config.DEPARTURE_SHIFT / 2)
        for vessel_id in self.vessel_ids:
            schedule = self.crawled_data.schedules_data[vessel_id]
            if len(schedule) > 1:
                self.STARTING_POINT = min(self.STARTING_POINT, schedule[0].departure - delta)

    def __process_vessels_nodes_ports(self, input_data: InputData):
        print ("process vessels")
        # choose used vessels
        vessels_count = self.config.vessel_config.VESSEL_COUNT
        ports_count = self.config.port_config.PORT_COUNT

        assert(ports_count >= vessels_count * 2) # minimum 2 ports per vessel

        ports_by_vessel = []
        for i in range(vessels_count):
            l = 2
            r = ports_count - (vessels_count - i - 1) * 2
            pcount = np.random.randint(l, r + 1)
            ports_by_vessel.append(pcount)
            ports_count -= pcount

        self.vessel_ids = self.crawled_data.schedules_data.keys()
        print ('vessel_ids count: ', len(self.vessel_ids))
        self.__calc_starting_point(self.crawled_data.schedules_data)
        print ('starting point: ', self.STARTING_POINT)
        min_teu, max_teu = self.__get_teu_bounds()
        port_name2id = dict()
        self.vessel_maerskid_to_id = dict()

        vessels_count = min(vessels_count, len(self.vessel_ids))
        sorted_vessels = list(sorted(self.crawled_data.dict_vessel_data.keys()))
        vessel_ids = np.random.choice(sorted_vessels, vessels_count, replace=False)


        all_ports = set()
        selected_ports = set()
        for vessel_id, vessel_ports_count in zip(vessel_ids, ports_by_vessel * len(vessel_ids)):
            schedule = self.__correct_schedule(self.crawled_data.schedules_data[vessel_id])

            port_names = list(sorted(set(map(lambda x: x.port.lower(), schedule))))

            random_ports = np.random.choice(port_names, min(vessel_ports_count, len(port_names)), replace=False)

            selected_ports |= set(random_ports)
            all_ports |= set(port_names)

        unselected_ports = all_ports - selected_ports
        k = self.config.port_config.PORT_COUNT - len(selected_ports)
        add_ports = np.random.choice(list(sorted(unselected_ports)), min(k, len(unselected_ports)), replace=False)
        selected_ports |= set(add_ports)
        for port_name in sorted(selected_ports):
            port = _generate_random_port(input_data, self.config, self.random_container)
            port.name = port_name
            register_port(input_data, self.config, self.random_container, port)
            port_name2id[port_name] = port.id_
            


        for vessel_id in vessel_ids:
            teu = self.crawled_data.dict_vessel_data[vessel_id]["TEU (Nominal)"]
            vessel = InputData.VesselData()
            vessel.speed_avg = self.random_container.vessel_rv_container.speed_rv.generate()
            vessel.capacity = teu if teu is not None else np.random.randint(min_teu, max_teu + 1)
            vessel.way = []
            path_nodes = []

            schedule = self.__correct_schedule(self.crawled_data.schedules_data[vessel_id])
            last_schedule_index = len(schedule)
            begin_time = None
            end_time = None
            for i, entry in enumerate(schedule):
                port_name = entry.port.lower()

                if port_name not in port_name2id:
                    continue

                port_id = port_name2id[port_name]
                arrival_time = None
                departure_time = None

                if i != 0:
                    # arrival node
                    arrival_time = float((entry.arrival - self.STARTING_POINT).total_seconds()) / SECONDS_IN_DAY
                    end_time = entry.arrival
                    to_node = InputData.Node(port_id, arrival_time, InputData.NodeType.arrival)
                    register_node(input_data, self.config, self.random_container, to_node)
                    path_nodes.append(to_node)
                if i != last_schedule_index:
                    # departure node
                    departure_time = float((entry.departure - self.STARTING_POINT).total_seconds()) / SECONDS_IN_DAY
                    begin_time = entry.departure if begin_time is None else begin_time
                    from_node = InputData.Node(port_id, departure_time, InputData.NodeType.departure)
                    register_node(input_data, self.config, self.random_container, from_node)
                    path_nodes.append(from_node)
                vessel.way.append(port_id)

            for i in range(1, len(path_nodes)):
                assert(path_nodes[i - 1].real_time <= path_nodes[i].real_time)

            print ("end_time: {}, begin_time: {}".format(end_time, begin_time))
            assert (float((end_time - begin_time).total_seconds()) / SECONDS_IN_DAY < self.config.event_config.TIME_MAX)

            register_vessel(input_data, self.config, self.random_container, vessel)
            self.vessel_maerskid_to_id[vessel_id] = vessel.id_
            # build vessel-path from nodes
            arc_array = make_arcs_from_nodes(path_nodes, vessel.id_)
            path = InputData.VesselPath(arc_array, vessel.id_)
            register_path(input_data, self.config, self.random_container, path)
            print ("register vessel {}, path = {}".format(vessel.id_, path))

    def __process_itineraries(self, input_data:InputData):
        process_itineraries(input_data, self.config, self.random_container)
        print ("itineraries processed !")

    def __process_allotments(self, input_data:InputData):
        process_allotments(input_data, self.config, self.random_container)
        print ("allotments processed !")

    def __process_events(self, input_data:InputData):
        process_events(input_data, self.config, self.random_container)
        print ("events processed !")

    def __set_port_coordinates(self, input_data:InputData):
        print("__set_port_coordinates")