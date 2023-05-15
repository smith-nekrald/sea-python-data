from typing import Union
from typing import Any

from abc import ABCMeta
from abc import abstractmethod

import numpy as np


class RandomVariable:
    __metaclass__ = ABCMeta

    def __init__(self):
        pass

    @abstractmethod
    def mean(self):
        pass

    @abstractmethod
    def generate(self):
        pass

    @abstractmethod
    def variance(self):
        pass

    def quantile(self):
        raise NotImplementedError("Not implemented")

    def pdf(self, x):
        raise NotImplementedError("Not implemented")

    def cdf(self, x):
        raise NotImplementedError("Not implemented")


class PoissonDistribution(RandomVariable):

    def __init__(self, var_lambda):
        super().__init__()
        self.lambda_ = var_lambda

    def mean(self):
        return self.lambda_

    def generate(self):
        return np.random.poisson(self.lambda_)

    def variance(self):
        return self.lambda_


class NormalDistribution(RandomVariable):
    def __init__(self, var_mean, var_std):
        super().__init__()
        self.mean = var_mean
        self.std = var_std

    def mean(self):
        return self.mean

    def generate(self):
        return np.random.normal(self.mean, self.std)

    def variance(self):
        return self.std ** 2


class UniformContinuousDistribution(RandomVariable):

    def __init__(self, var_from, var_to):
        super().__init__()
        self.from_ = var_from
        self.to = var_to

    def mean(self):
        return (self.from_ + self.to) / 2.

    def generate(self):
        return np.random.uniform(self.from_, self.to)

    def variance(self):
        return 1. / 12. * ((self.to - self.from_) ** 2)


class UniformDiscreteDistribution(RandomVariable):

    def __init__(self, var_from, var_to):
        super().__init__()
        self.from_ = var_from
        self.to = var_to

    def mean(self):
        return (self.from_ + self.to) / 2.

    def generate(self):
        return np.random.randint(self.from_, self.to + 1)

    def variance(self):
        return ((self.to - self.from_ + 1)**2 - 1) / 12.


class ConstantDistribution(RandomVariable):

    def __init__(self, var_constant):
        super().__init__()
        self.val = var_constant

    def mean(self):
        return self.val

    def generate(self):
        return self.val

    def variance(self):
        return 0.


class BinomialDistribution(RandomVariable):

    def __init__(self, throw_count, proba):
        super().__init__()
        self.throw_count = throw_count
        self.proba = proba

    def mean(self):
        return self.throw_count * self.proba

    def generate(self):
        return np.random.binomial(self.throw_count, self.proba)

    def variance(self):
        return self.throw_count * self.proba * (1. - self.proba)

    def __str__(self):
        result = "RandomVariable: type = binomial count = " + str(self.throw_count) + " proba = " + str(self.proba)
        return result

    def __repr__(self):
        return self.__str__()


RandomType = Union[RandomVariable, BinomialDistribution, PoissonDistribution, NormalDistribution,
                   UniformContinuousDistribution, UniformDiscreteDistribution, ConstantDistribution]