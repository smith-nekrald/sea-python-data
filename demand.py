from typing import Type

import math
from abc import ABCMeta
from abc import abstractmethod
from enum import Enum

from random_builder import RandomBuilder


class DemandType(Enum):
    exponential: str = "DemandType.exponential"
    linear: str = "DemandType.linear"


class AbstractDemand:

    __metaclass__ = ABCMeta

    def __init__(self):
        pass

    @abstractmethod
    def get_rv(self, price: float):
        pass


class ExponentialDemand(AbstractDemand):

    def __init__(self, scale: float, sensitivity: float):
        super().__init__()
        self.scale = float(scale)
        self.sensitivity = float(sensitivity)

    def get_rv(self, price: float):
        var_lambda = self.scale * math.exp(-self.sensitivity * price)
        return RandomBuilder.create_poisson(var_lambda)

    def __str__(self):
        result = ("Demand: type = DemandType.exponential "
                  "scale = {0} sensitivity = {1}").format(
           self.scale, self.sensitivity
        )
        return result

    def __repr__(self):
        return self.__str__()


class LinearDemand(AbstractDemand):

    def __init__(self, additive: float, multiplicative: float):
        super().__init__()
        self.additive = additive
        self.multiplicative = multiplicative

    def get_rv(self, price: float):
        var_lambda = self.multiplicative * price + self.additive
        var_lambda = max(var_lambda, 0.)
        return RandomBuilder.create_poisson(var_lambda)

    def __str__(self):
        result = ("Demand: type = DemandType.linear "
                  "multiplicative = {0} additive = {1} ").format(
            self.multiplicative, self.additive
        )
        return result

    def __repr__(self):
        return self.__str__()


def demand_factory_method(demand_type, *params):
    if demand_type is DemandType.exponential:
        scale, sensitivity = params
        return ExponentialDemand(scale, sensitivity)
    elif demand_type is DemandType.linear:
        additive, multiplicative = params
        return LinearDemand(additive, multiplicative)
    else:
        raise ValueError("demand_type is of unrecognized type.")