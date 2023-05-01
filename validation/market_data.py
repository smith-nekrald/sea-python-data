import numpy

from generation.input_data import InputData
from demand import LinearDemand
from demand import ExponentialDemand


class MarketData:
    def __init__(self):
        # [id_event(pricing)][id_itinerary] -> array of buyers with willingness to pay
        self.id_event_to_wpay = dict()

        # [id_allotment][id_itinerary] -> shown amount for itinerary
        self.allotment_show_count = []

        # [id_itinerary] -> array_of_tuples (pricing_event_id, index_in_sample, willingness_to_pay, 0|1)
        self.spot_show_tuples = []


def create_market_data(input_data: InputData, make_cleaning=False):
    market_data = MarketData()
    market_data.spot_show_tuples = [list() for _ in input_data.array_itineraries]
    market_data.allotment_show_count = [dict() for _ in input_data.array_allotments]

    for allotment in input_data.array_allotments:
        count_dict = dict()
        for entry in allotment.entries:
            itinerary_id = entry.itinerary.id_
            shown_count = entry.show_rv.generate()
            count_dict[itinerary_id] = shown_count
        market_data.allotment_show_count[allotment.id_] = count_dict

    if make_cleaning:
        if hasattr(input_data, 'array_arcs'):
            del input_data.array_arcs
        if hasattr(input_data, 'array_allotment_entries'):
            del input_data.array_allotment_entries
        if hasattr(input_data, 'array_nodes'):
            del input_data.array_nodes
        if hasattr(input_data, 'array_ports'):
            del input_data.array_ports
        if hasattr(input_data, 'array_vessels'):
            del input_data.array_vessels

    for event_index, event in enumerate(input_data.array_events):
        if event.type_ is InputData.EventType.pricing:
            market_data.id_event_to_wpay[event.relative_time] = dict()
            for id_itinerary, demand in zip(event.related_itinerary_ids, event.demands):
                if type(demand) is LinearDemand:
                    sample_size = int(demand.additive)
                    uniform_right = - demand.additive / demand.multiplicative
                    uniform_left = 0
                    sample = numpy.random.uniform(uniform_left, uniform_right, sample_size)
                elif type(demand) is ExponentialDemand:
                    sample_size = int(demand.scale + 1)
                    mean = 1. / demand.sensitivity
                    sample = numpy.random.exponential(mean, sample_size)
                else:
                    raise ValueError("Demand is of unrecognized type.")
                for index, value in enumerate(sample):
                    market_data.spot_show_tuples[id_itinerary].append([event.relative_time, index, value, 2])
                market_data.id_event_to_wpay[event.relative_time][id_itinerary] = sample
        elif event.type_ is InputData.EventType.cutoff:
            for id_itinerary in event.related_itinerary_ids:
                itinerary = input_data.array_itineraries[id_itinerary]
                show_rate_proba = itinerary.show_rv_func.estimated_proba
                realizations = numpy.random.binomial(1, show_rate_proba,
                                                     len(market_data.spot_show_tuples[id_itinerary]))
                for index, entry in enumerate(market_data.spot_show_tuples[id_itinerary]):
                    entry[3] = realizations[index]
                market_data.spot_show_tuples[id_itinerary].sort(key=lambda x: x[1])

    return market_data


def write_market_data(market_data: MarketData, file_address: str):
    with open(file_address, "w") as output:
        print("MarketData:", file=output)
        print("id_event_to_wpay", file=output)
        print(len(market_data.id_event_to_wpay), file=output)
        for id_event, sample_dict in sorted(market_data.id_event_to_wpay.items()):
            print(len(sample_dict), file=output)
            for id_itinerary, sample in sorted(sample_dict.items()):
                print(id_event, id_itinerary, len(sample), sep=' ', file=output)
                for entry in sample:
                    print(entry, sep=' ', end=' ', file=output)
                print("", file=output)

        print("allotment_show_count", file=output)
        print(len(market_data.allotment_show_count), file=output)
        for id_allotment, count_dict in enumerate(market_data.allotment_show_count):
            print(id_allotment, len(count_dict), file=output)
            for id_itinerary, show_count in sorted(count_dict.items()):
                print(id_allotment, id_itinerary, show_count, sep=' ', file=output)

        print("spot_show_tuples", file=output)
        print(len(market_data.spot_show_tuples), file=output)
        for id_itinerary, entry in enumerate(market_data.spot_show_tuples):
            print(id_itinerary, len(entry), file=output)
            for realization in entry:
                print(id_itinerary, realization[0], realization[1], realization[2], realization[3], file=output)


def read_market_data(file_address: str):
    market_data = MarketData()
    with open(file_address, "r") as input_file:
        input_file.readline()
        input_file.readline()
        pricing_event_count = int(input_file.readline().strip().split()[0])
        for index_pricing_event in range(pricing_event_count):
            related_itinerary_count = int(input_file.readline().strip().split()[0])
            for index_itinerary in range(related_itinerary_count):
                line = input_file.readline().strip().split()
                relative_time = int(line[0])
                if relative_time not in market_data.id_event_to_wpay:
                    market_data.id_event_to_wpay[relative_time] = dict()
                event_dict = market_data.id_event_to_wpay[relative_time]
                itinerary_id = int(line[1])
                sample_len = int(line[2])
                sample = []
                line = input_file.readline().strip().split()
                for index_sample in range(0, sample_len):
                    sample.append(float(line[index_sample]))
                event_dict[itinerary_id] = sample
        input_file.readline()
        allotment_count = int(input_file.readline().strip().split()[0])
        market_data.allotment_show_count = [dict() for _ in range(allotment_count)]
        for _ in range(allotment_count):
            dict_len = int(input_file.readline().strip().split()[1])
            for index in range(dict_len):
                info_line = input_file.readline().strip().split()
                id_allotment = int(info_line[0])
                id_itinerary = int(info_line[1])
                show_count = int(info_line[2])
                market_data.allotment_show_count[id_allotment][id_itinerary] = show_count

        input_file.readline()
        itinerary_count = int(input_file.readline().strip().split()[0])
        market_data.spot_show_tuples = [list() for _ in range(itinerary_count)]
        for _ in range(itinerary_count):
            list_len = int(input_file.readline().strip().split()[1])
            for index in range(list_len):
                info_line = input_file.readline().strip().split()
                id_itinerary = int(info_line[0])
                relative_time = int(info_line[1])
                index_in_sample = int(info_line[2])
                willingness_to_pay = float(info_line[3])
                show_flag = int(info_line[4])
                market_data.spot_show_tuples[id_itinerary].append([relative_time, index_in_sample,
                                                                   willingness_to_pay, show_flag])
        for id_itinerary in range(itinerary_count):
            market_data.spot_show_tuples[id_itinerary].sort(key=lambda x: x[1])
    return market_data

