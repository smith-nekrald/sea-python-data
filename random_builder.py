
from random_variable import (
    PoissonDistribution, NormalDistribution, ConstantDistribution,
    UniformContinuousDistribution,
    UniformDiscreteDistribution, BinomialDistribution
)


class RandomBuilder:

    @staticmethod
    def create_poisson(var_lambda):
        return PoissonDistribution(var_lambda)

    @staticmethod
    def create_gaussian(var_mean, var_std):
        return NormalDistribution(var_mean, var_std)

    @staticmethod
    def create_constant(var_constant):
        return ConstantDistribution(var_constant)

    @staticmethod
    def create_uniform_continuous(var_from, var_to):
        return UniformContinuousDistribution(var_from, var_to)

    @staticmethod
    def create_uniform_discrete(var_from, var_to):
        return UniformDiscreteDistribution(var_from, var_to)

    @staticmethod
    def create_binomial(throw_count, success_proba):
        return BinomialDistribution(throw_count, success_proba)

    @staticmethod
    def create_bernoulli(success_proba):
        return BinomialDistribution(1, success_proba)
