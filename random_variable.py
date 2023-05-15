from typing import Union
from typing import Any

from abc import ABC
from abc import abstractmethod

import numpy as np


class RandomVariable(ABC):

    @abstractmethod
    def mean(self) -> float:
        raise NotImplementedError("Abstract method.")

    @abstractmethod
    def generate(self) -> Any:
        raise NotImplementedError("Abstract method.")

    @abstractmethod
    def variance(self) -> float:
        raise NotImplementedError("Abstract method.")


class PoissonDistribution(RandomVariable):

    def __init__(self, var_lambda: float) -> None:
        super().__init__()
        self.lambda_: float = var_lambda

    def mean(self) -> float:
        return self.lambda_

    def generate(self) -> int:
        return np.random.poisson(self.lambda_)

    def variance(self) -> float:
        return self.lambda_


class NormalDistribution(RandomVariable):
    def __init__(self, var_mean: float, var_std: float) -> None:
        super().__init__()
        self.mean: float = var_mean
        self.std: float = var_std

    def mean(self) -> float:
        return self.mean

    def generate(self) -> float:
        return np.random.normal(self.mean, self.std)

    def variance(self) -> float:
        return self.std ** 2


class UniformContinuousDistribution(RandomVariable):

    def __init__(self, var_from: float, var_to: float) -> None:
        super().__init__()
        self.from_: float = var_from
        self.to: float = var_to

    def mean(self) -> float:
        return (self.from_ + self.to) / 2.

    def generate(self) -> float:
        return np.random.uniform(self.from_, self.to)

    def variance(self) -> float:
        return 1. / 12. * ((self.to - self.from_) ** 2)


class UniformDiscreteDistribution(RandomVariable):

    def __init__(self, var_from: int, var_to: int) -> None:
        super().__init__()
        self.from_: int = var_from
        self.to: int = var_to

    def mean(self) -> float:
        return (self.from_ + self.to) / 2.

    def generate(self) -> int:
        return np.random.randint(self.from_, self.to + 1)

    def variance(self) -> float:
        return ((self.to - self.from_ + 1)**2 - 1) / 12.


class ConstantDistribution(RandomVariable):

    def __init__(self, var_constant: Any) -> None:
        super().__init__()
        self.val: Any = var_constant

    def mean(self) -> float:
        return float(self.val)

    def generate(self) -> Any:
        return self.val

    def variance(self) -> float:
        return 0.


class BinomialDistribution(RandomVariable):

    def __init__(self, throw_count: int, proba: float) -> None:
        super().__init__()
        self.throw_count: int = throw_count
        self.proba: float = proba

    def mean(self) -> float:
        return self.throw_count * self.proba

    def generate(self) -> int:
        return np.random.binomial(self.throw_count, self.proba)

    def variance(self) -> float:
        return self.throw_count * self.proba * (1. - self.proba)

    def __str__(self) -> str:
        return f"RandomVariable: type = binomial count = {self.throw_count} proba = {self.proba}"

    def __repr__(self) -> str:
        return self.__str__()


RandomType: Any = Union[RandomVariable, BinomialDistribution, PoissonDistribution, NormalDistribution,
                        UniformContinuousDistribution, UniformDiscreteDistribution, ConstantDistribution]