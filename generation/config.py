from demand import DemandType


class GenerationConfig:

    class PortGenerationConfig:
        def __init__(self):
            self.HIRING_LOWER = 22.
            self.HIRING_UPPER = 30.
            self.OFF_HIRING_LOWER = 15.
            self.OFF_HIRING_UPPER = 20.
            self.HIRING_ADJUST_COEF = 2.
            self.LOAD_LOWER = 10.
            self.LOAD_UPPER = 15.
            self.OFF_LOAD_LOWER = 10.
            self.OFF_LOAD_UPPER = 15.
            self.INITIAL_LOWER = 0
            self.INITIAL_UPPER = 0
            self.FINAL_LOWER = 0
            self.FINAL_UPPER = 0
            self.PORT_COUNT = 15
            self.PORT_MIN_X = 0.
            self.PORT_MAX_X = 2300.
            self.PORT_MIN_Y = 0.
            self.PORT_MAX_Y = 1500.
            self.GEOGRAPHY_COUNT = 2
            self.GEO_SZ = 100.0
            self.MIN_GEO_COUNT = 3
            self.MIN_STORAGE_COST = 10.
            self.MAX_STORAGE_COST = 20.

        def restore_types(self):
            self.HIRING_LOWER = float(self.HIRING_LOWER)
            self.HIRING_UPPER = float(self.HIRING_UPPER)
            self.OFF_HIRING_LOWER = float(self.OFF_HIRING_LOWER)
            self.OFF_HIRING_UPPER = float(self.OFF_HIRING_UPPER)
            self.HIRING_ADJUST_COEF = float(self.HIRING_ADJUST_COEF)
            self.LOAD_LOWER = float(self.LOAD_LOWER)
            self.LOAD_UPPER = float(self.LOAD_UPPER)
            self.OFF_LOAD_LOWER = float(self.OFF_LOAD_LOWER)
            self.OFF_LOAD_UPPER = float(self.OFF_LOAD_UPPER)
            self.INITIAL_LOWER = int(self.INITIAL_LOWER)
            self.INITIAL_UPPER = int(self.INITIAL_UPPER)
            self.FINAL_LOWER = int(self.FINAL_LOWER)
            self.FINAL_UPPER = int(self.FINAL_UPPER)
            self.PORT_COUNT = int(self.PORT_COUNT)
            self.PORT_MIN_X = float(self.PORT_MIN_X)
            self.PORT_MAX_X = float(self.PORT_MAX_X)
            self.PORT_MIN_Y = float(self.PORT_MIN_Y)
            self.PORT_MAX_Y = float(self.PORT_MAX_Y)
            self.GEOGRAPHY_COUNT = int(self.GEOGRAPHY_COUNT)
            self.GEO_SZ = float(self.GEO_SZ)
            self.MIN_GEO_COUNT = int(self.MIN_GEO_COUNT)
            self.MIN_STORAGE_COST = float(self.MIN_STORAGE_COST)
            self.MAX_STORAGE_COST = float(self.MAX_STORAGE_COST)

    class VesselGenerationConfig:
        def __init__(self):
            self.VESSEL_COUNT = 10
            self.MIN_CIRCLE_LEN = 0
            self.MAX_CIRCLE_LEN = 7
            self.MIN_TEU_SIZE = 1000
            self.MAX_TEU_SIZE = 20000
            # All period lengths are measured in days.
            self.SINGLE_PERIOD = 7  # Stands for 1 week.
            self.FULL_TIME_PERIOD = 26 * self.SINGLE_PERIOD  # Stands for 26 weeks.
            self.FORWARD_LOOK = 3 * self.SINGLE_PERIOD
            # Wait periods on arrivals.
            self.MIN_WAIT = 0.3
            self.MAX_WAIT = 1.2
            # Time before start of period.
            self.MIN_SHIFT = 0.
            self.MAX_SHIFT = 6.
            # Speed diapason for vessels.
            self.MIN_SPEED = 450.
            self.MAX_SPEED = 500.

        def restore_types(self):
            self.VESSEL_COUNT = int(self.VESSEL_COUNT)
            self.MIN_CIRCLE_LEN  = int(self.MIN_CIRCLE_LEN)
            self.MAX_CIRCLE_LEN  = int(self.MAX_CIRCLE_LEN)
            self.MIN_TEU_SIZE = int(self.MIN_TEU_SIZE)
            self.MAX_TEU_SIZE = int(self.MAX_TEU_SIZE)
            self.SINGLE_PERIOD = int(self.SINGLE_PERIOD)
            self.FULL_TIME_PERIOD = int(self.FULL_TIME_PERIOD)
            self.FORWARD_LOOK = int(self.FORWARD_LOOK)
            self.MIN_WAIT = float(self.MIN_WAIT)
            self.MAX_WAIT = float(self.MAX_WAIT)
            self.MIN_SHIFT = float(self.MIN_SHIFT)
            self.MAX_SHIFT = float(self.MAX_SHIFT)
            self.MIN_SPEED = float(self.MIN_SPEED)
            self.MAX_SPEED = float(self.MAX_SPEED)

    class EconomicConfig:
        def __init__(self):
            self.MAGIC_LINEAR_MULTIPLIER = 3.1
            self.COST_PER_MILE = 30.0
            self.SPOT_SHOW_MIN_PROBA = 0.8
            self.SPOT_SHOW_MAX_PROBA = 0.95
            self.LONG_SHOW_MIN_PROBA = 0.6
            self.LONG_SHOW_MAX_PROBA = 0.9
            self.LONG_RETURN_RATIO = 0.8
            self.MIN_ALLOTMENT_ENTRIES_PER_ITINERARY = 1
            self.MAX_ALLOTMENT_ENTRIES_PER_ITINERARY = 6
            self.MIN_ENTRIES_IN_ALLOTMENT = 1
            self.MAX_ENTRIES_IN_ALLOTMENT = 4
            self.MIN_GROUP_SIZE = 1
            self.MAX_GROUP_SIZE = 3
            self.ALLOTMENT_PRICE_FLUCTUATION_MIN = -5.0
            self.ALLOTMENT_PRICE_FLUCTUATION_MAX = 5.0
            self.COST_RATIO_POWER = 0.95
            self.SENSITIVITY_RATIO_POWER = 0.98
            self.SPOT_RETURN_RATIO = 0.6
            self.LEASE_COST_MIN = 18.0
            self.LEASE_COST_MAX = 23.0
            self.DECLINE_COST_RATIO = 5.0
            self.ITINERARY_SELECTION_RATIO = 0.7

        def restore_types(self):
            self.MAGIC_LINEAR_MULTIPLIER = float(self.MAGIC_LINEAR_MULTIPLIER)
            self.COST_PER_MILE = float(self.COST_PER_MILE)
            self.SPOT_SHOW_MIN_PROBA = float(self.SPOT_SHOW_MIN_PROBA)
            self.SPOT_SHOW_MAX_PROBA = float(self.SPOT_SHOW_MAX_PROBA)
            self.LONG_SHOW_MIN_PROBA = float(self.LONG_SHOW_MIN_PROBA)
            self.LONG_SHOW_MAX_PROBA = float(self.LONG_SHOW_MAX_PROBA)
            self.LONG_RETURN_RATIO = float(self.LONG_RETURN_RATIO)
            self.MIN_ALLOTMENT_ENTRIES_PER_ITINERARY = int(self.MIN_ALLOTMENT_ENTRIES_PER_ITINERARY)
            self.MAX_ALLOTMENT_ENTRIES_PER_ITINERARY = int(self.MAX_ALLOTMENT_ENTRIES_PER_ITINERARY)
            self.MIN_ENTRIES_IN_ALLOTMENT = int(self.MIN_ENTRIES_IN_ALLOTMENT)
            self.MAX_ENTRIES_IN_ALLOTMENT = int(self.MAX_ENTRIES_IN_ALLOTMENT)
            self.MIN_GROUP_SIZE = int(self.MIN_GROUP_SIZE)
            self.MAX_GROUP_SIZE = int(self.MAX_GROUP_SIZE)
            self.ALLOTMENT_PRICE_FLUCTUATION_MIN = float(self.ALLOTMENT_PRICE_FLUCTUATION_MIN)
            self.ALLOTMENT_PRICE_FLUCTUATION_MAX = float(self.ALLOTMENT_PRICE_FLUCTUATION_MAX)
            self.COST_RATIO_POWER = float(self.COST_RATIO_POWER)
            self.SENSITIVITY_RATIO_POWER = float(self.SENSITIVITY_RATIO_POWER)
            self.SPOT_RETURN_RATIO = float(self.SPOT_RETURN_RATIO)
            self.LEASE_COST_MIN = float(self.LEASE_COST_MIN)
            self.LEASE_COST_MAX = float(self.LEASE_COST_MAX)
            self.DECLINE_COST_RATIO = float(self.DECLINE_COST_RATIO)
            self.ITINERARY_SELECTION_RATIO = float(self.ITINERARY_SELECTION_RATIO)

    class EventConfig:
        def __init__(self):
            self.TIME_MAX = 365
            self.CUTOFF_SHIFT = 4
            self.START_PRICING_SHIFT = 90
            self.DEPARTURE_SHIFT = 100
            self.PRICING_STAGES = 4

        def restore_types(self):
            self.TIME_MAX = int(self.TIME_MAX)
            self.CUTOFF_SHIFT = int(self.CUTOFF_SHIFT)
            self.START_PRICING_SHIFT = int(self.START_PRICING_SHIFT)
            self.DEPARTURE_SHIFT = int(self.DEPARTURE_SHIFT)
            self.PRICING_STAGES = int(self.PRICING_STAGES)

    def __init__(self):
        self.USE_PRICING_STAGES = True
        self.USE_INPUT_MAERSK = False
        self.USE_INPUT_SIMPLE_CYCLES = True
        self.SIMPLE_CYCLE_COUNT = 5
        self.INFINITY = 1e100
        self.SPOT_DEMAND_TYPE = DemandType.exponential
        self.LONG_DEMAND_TYPE = DemandType.exponential
        self.PRICING_SPOT_GEOGRAPHY_COEFF = [[0.1, 1.0], [0.5, 0.1]]
        self.CAPACITY_SPOT_GEOGRAPHY_COEFF = [[0.35, 0.4], [0.3, 0.34]]
        self.PRICING_LONG_GEOGRAPHY_COEFF = [[0.1, 1.5], [0.8, 0.1]]
        self.CAPACITY_LONG_GEOGRAPHY_COEFF = [[0.35, 0.4], [0.3, 0.34]]
        self.port_config = GenerationConfig.PortGenerationConfig()
        self.vessel_config = GenerationConfig.VesselGenerationConfig()
        self.economic_config = GenerationConfig.EconomicConfig()
        self.event_config = GenerationConfig.EventConfig()


def _print_matrix(matrix, name, output_file):
    print(name, file=output_file)
    matrix_size = len(matrix)
    print("MATRIX_SIZE", matrix_size, file=output_file)
    for i in range(matrix_size):
        for j in range(matrix_size):
            print(matrix[i][j], sep=' ', end=' ', file=output_file)
        print("", file=output_file)


def write_config(config: GenerationConfig, file_address):
    with open(file_address, "w") as output_file:
        print("RANDSEED", config.RANDSEED, file=output_file)
        print("SAMPLES_COUNT", config.SAMPLES_COUNT, file=output_file)
        print("USE_PRICING_STAGES", config.USE_PRICING_STAGES, file=output_file)
        print("USE_INPUT_MAERSK", config.USE_INPUT_MAERSK, file=output_file)
        print("USE_INPUT_SIMPLE_CYCLES", config.USE_INPUT_SIMPLE_CYCLES, file=output_file)
        print("SIMPLE_CYCLE_COUNT", config.SIMPLE_CYCLE_COUNT, file=output_file)
        print("INFINITY", config.INFINITY, file=output_file)
        print("SPOT_DEMAND_TYPE", config.SPOT_DEMAND_TYPE, file=output_file)
        print("LONG_DEMAND_TYPE", config.LONG_DEMAND_TYPE, file=output_file)
        _print_matrix(config.PRICING_SPOT_GEOGRAPHY_COEFF, "PRICING_SPOT_GEOGRAPHY_COEFF", output_file)
        _print_matrix(config.PRICING_LONG_GEOGRAPHY_COEFF, "PRICING_LONG_GEOGRAPHY_COEFF", output_file)
        _print_matrix(config.CAPACITY_SPOT_GEOGRAPHY_COEFF, "CAPACITY_SPOT_GEOGRAPHY_COEFF", output_file)
        _print_matrix(config.CAPACITY_LONG_GEOGRAPHY_COEFF, "CAPACITY_LONG_GEOGRAPHY_COEFF", output_file)
        configs = [config.port_config, config.vessel_config, config.economic_config, config.event_config]
        names = ["PortConfig", "VesselConfig", "EconomicConfig", "EventConfig"]
        for entry_config, config_name in zip(configs, names):
            print(config_name, len(entry_config.__dict__), file=output_file)
            targets = []
            for key, value in entry_config.__dict__.items():
                targets.append((key, value))
            targets.sort()
            for key, value in targets:
                print(key, value, file=output_file)


def _read_str_config(input_file, config_type):
    line_config = input_file.readline().split()
    values_count = int(line_config[1])
    config = config_type()
    for _ in range(values_count):
        line = input_file.readline().split()
        config.__dict__[line[0]] = line[1]
    return config


def _read_demand_type(input_file):
    line_demand_type = input_file.readline().split()
    if line_demand_type[1] == "DemandType.linear":
        return DemandType.linear
    elif line_demand_type[1] == "DemandType.exponential":
        return DemandType.exponential
    else:
        raise ValueError("Demand of unknown type")


def _read_matrix(input_file):
    input_file.readline().split()
    line_size = input_file.readline().split()
    matrix_size = int(line_size[1])
    matrix = [[0 for _ in range(matrix_size)] for _ in range(matrix_size)]
    for i in range(matrix_size):
        line_row = input_file.readline().split()
        for j in range(matrix_size):
            matrix[i][j] = float(line_row[j])
    return matrix


def read_config(file_address):
    config = GenerationConfig()
    with open(file_address, "r") as input_file:
        line_randseed = input_file.readline().split()
        config.RANDSEED = int(line_randseed[1])
        line_samples_count = input_file.readline().split()
        config.SAMPLES_COUNT = int(line_samples_count[1])
        line_pricing_stages = input_file.readline().split()
        config.USE_PRICING_STAGES = (line_pricing_stages[1] == 'True')
        line_maersk = input_file.readline().split()
        config.USE_INPUT_MAERSK = (line_maersk[1] == 'True')
        line_simple_input = input_file.readline().split()
        config.USE_INPUT_SIMPLE_CYCLES = (line_simple_input[1] == 'True')
        line_cycle_count = input_file.readline().split()
        config.SIMPLE_CYCLE_COUNT = int(line_cycle_count[1])
        line_infinity = input_file.readline().split()
        config.INFINITY = float(line_infinity[1])
        config.SPOT_DEMAND_TYPE = _read_demand_type(input_file)
        config.LONG_DEMAND_TYPE = _read_demand_type(input_file)
        config.PRICING_SPOT_GEOGRAPHY_COEFF = _read_matrix(input_file)
        config.PRICING_LONG_GEOGRAPHY_COEFF = _read_matrix(input_file)
        config.CAPACITY_SPOT_GEOGRAPHY_COEFF = _read_matrix(input_file)
        config.CAPACITY_LONG_GEOGRAPHY_COEFF = _read_matrix(input_file)
        port_config = _read_str_config(input_file, GenerationConfig.PortGenerationConfig)
        port_config.restore_types()
        config.port_config = port_config
        vessel_config = _read_str_config(input_file, GenerationConfig.VesselGenerationConfig)
        vessel_config.restore_types()
        config.vessel_config = vessel_config
        economic_config = _read_str_config(input_file, GenerationConfig.EconomicConfig)
        economic_config.restore_types()
        config.economic_config = economic_config
        event_config = _read_str_config(input_file, GenerationConfig.EventConfig)
        event_config.restore_types()
        config.event_config = event_config
    return config
