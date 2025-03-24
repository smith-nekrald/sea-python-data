""" Module for randomly shocking market data."""

# Author: Aliaksandr Nekrashevich
# Email: aliaksandr.nekrashevich@queensu.ca
# (c) Smith School of Business, 2025

from typing import List
from typing import Dict
from typing import Tuple
from typing import Union
import random

import numpy as np

from validation.market_data import MarketData
from generation.input_data import InputData
from generation.config import GenerationConfig
from generation.random_container import RandomContainer


def shock_market_data(market_data: MarketData,
                      shock_config: GenerationConfig.ShockConfig,
                      shock_container: RandomContainer.ShockContainer) -> None:
    """ Applies shocks to particular market data instance.

    Args:
        market_data: Market data instance to be shocked.
        shock_config: Shock configuration.
        shock_container: Random container for shocks.
    """
    assert shock_config.N_SHOCK_EVENTS != 0
    places_for_shock: List[Tuple[int, int]] = list()

    id_event: int; id_itinerary: int; wpay_dict: Dict[int, List[float]]; wpay_list: List[float]
    for id_event, wpay_dict in market_data.id_event_to_wpay.items():
        for id_itinerary, wpay_list in wpay_dict.items():
            places_for_shock.append((id_event, id_itinerary))

    idx_shock: int
    for idx_shock in range(shock_config.N_SHOCK_EVENTS):
        place_count: int = shock_container.generate_place_count()
        place_count = min(place_count, len(places_for_shock))
        shock_scale: float = shock_container.generate_shock_scale()
        for id_event, id_itinerary in random.sample(places_for_shock, k=place_count):
            wpay_list: Union[np.array, List[float]] = np.array(
                market_data.id_event_to_wpay[id_event][id_itinerary], dtype=np.float32)
            wpay_list *= shock_scale
            market_data.id_event_to_wpay[id_event][id_itinerary] = wpay_list.tolist()
