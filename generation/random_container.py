from generation.config import GenerationConfig
from random_builder import RandomBuilder
import numpy as np


class RandomContainer:

    class GeometryRVContainer:
        def __init__(self, config: GenerationConfig):
            port_config = config.port_config
            self.x_left_coord_rv = RandomBuilder.create_uniform_continuous(
                port_config.PORT_MIN_X,
                port_config.PORT_MIN_X + port_config.GEO_SZ
            )
            self.x_right_coord_rv = RandomBuilder.create_uniform_continuous(
                port_config.PORT_MAX_X - port_config.GEO_SZ,
                port_config.PORT_MAX_X
            )

            self.y_coord_rv = RandomBuilder.create_uniform_continuous(
                port_config.PORT_MIN_Y, port_config.PORT_MAX_Y
            )
            assert(port_config.PORT_COUNT > port_config.MIN_GEO_COUNT > 0)
            self.geography_amount_rv = RandomBuilder.create_uniform_discrete(
                port_config.MIN_GEO_COUNT,
                port_config.PORT_COUNT - port_config.MIN_GEO_COUNT
            )

    class PortRVContainer:
        def __init__(self, config: GenerationConfig):
            port_config = config.port_config
            self.initial_container_count_rv = RandomBuilder.create_uniform_discrete(
                port_config.INITIAL_LOWER, port_config.INITIAL_UPPER
            )
            self.final_container_count_rv = RandomBuilder.create_uniform_discrete(
                port_config.FINAL_LOWER, port_config.FINAL_UPPER
            )
            self.hiring_cost_rv = RandomBuilder.create_uniform_continuous(
                port_config.HIRING_LOWER, port_config.HIRING_UPPER
            )
            self.load_cost_rv = RandomBuilder.create_uniform_continuous(
                port_config.LOAD_LOWER, port_config.LOAD_UPPER
            )
            self.off_load_cost_rv = RandomBuilder.create_uniform_continuous(
                port_config.OFF_LOAD_LOWER, port_config.OFF_LOAD_UPPER
            )
            self.off_hiring_cost_rv = RandomBuilder.create_uniform_continuous(
                port_config.OFF_HIRING_LOWER, port_config.OFF_HIRING_UPPER
            )
            self.storage_cost_rv = RandomBuilder.create_uniform_continuous(
                port_config.MIN_STORAGE_COST, port_config.MAX_STORAGE_COST
            )

    class VesselRVContainer:
        def __init__(self, config: GenerationConfig):
            vessel_config = config.vessel_config
            port_config = config.port_config
            self.way_point_rv = RandomBuilder.create_uniform_discrete(
                0, port_config.PORT_COUNT - 1
            )
            self.way_len_rv = RandomBuilder.create_uniform_discrete(
                vessel_config.MIN_CIRCLE_LEN,
                vessel_config.MAX_CIRCLE_LEN
            )
            self.teu_rv = RandomBuilder.create_uniform_discrete(
                config.vessel_config.MIN_TEU_SIZE,
                config.vessel_config.MAX_TEU_SIZE
            )
            self.speed_rv = RandomBuilder.create_uniform_continuous(
                vessel_config.MIN_SPEED, vessel_config.MAX_SPEED
            )
            self.shift_rv = RandomBuilder.create_uniform_continuous(
                vessel_config.MIN_SHIFT,
                vessel_config.MAX_SHIFT
            )
            self.wait_rv = RandomBuilder.create_uniform_continuous(
                vessel_config.MIN_WAIT,
                vessel_config.MAX_WAIT
            )

    class EconomyRVContainer:
        def __init__(self, config: GenerationConfig):
            economic_config = config.economic_config
            self.allotment_entry_count_rv = RandomBuilder.create_uniform_discrete(
                economic_config.MIN_ALLOTMENT_ENTRIES_PER_ITINERARY,
                economic_config.MAX_ALLOTMENT_ENTRIES_PER_ITINERARY
            )
            self.allotment_size_rv = RandomBuilder.create_uniform_discrete(
                economic_config.MIN_ENTRIES_IN_ALLOTMENT,
                economic_config.MAX_ENTRIES_IN_ALLOTMENT
            )
            self.group_size_rv = RandomBuilder.create_uniform_discrete(
                economic_config.MIN_GROUP_SIZE,
                economic_config.MAX_GROUP_SIZE
            )
            self.spot_show_ratio_generator_rv = RandomBuilder.create_uniform_continuous(
                economic_config.SPOT_SHOW_MIN_PROBA, economic_config.SPOT_SHOW_MAX_PROBA
            )
            self.long_show_ratio_generator_rv = RandomBuilder.create_uniform_continuous(
                economic_config.LONG_SHOW_MIN_PROBA, economic_config.LONG_SHOW_MAX_PROBA
            )
            self.allotment_price_fluctuation_rv = RandomBuilder.create_uniform_continuous(
                economic_config.ALLOTMENT_PRICE_FLUCTUATION_MIN,
                economic_config.ALLOTMENT_PRICE_FLUCTUATION_MAX
            )
            self.lease_cost_rv = RandomBuilder.create_uniform_continuous(
                economic_config.LEASE_COST_MIN,
                economic_config.LEASE_COST_MAX
            )
            self.store_itinerary_rv = RandomBuilder.create_binomial(
                1,
                economic_config.ITINERARY_SELECTION_RATIO
            )

# Logic section for RandomCreator.

    def __init__(self, config: GenerationConfig):
        self.geometry_rv_container = self.GeometryRVContainer(config)
        self.port_rv_container = self.PortRVContainer(config)
        self.vessel_rv_container = self.VesselRVContainer(config)
        self.economic_rv_container = self.EconomyRVContainer(config)
