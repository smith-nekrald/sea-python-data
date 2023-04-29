from random_builder import RandomBuilder


class ShowRate:

    def __init__(self, estimated_proba):
        self.estimated_proba = estimated_proba

    def get_show_rv(self, full_count):
        return RandomBuilder.create_binomial(full_count, self.estimated_proba)

    def setup_deterministic_model(self, model, variable):
        raise NotImplementedError("ShowRate::setup_deterministic_model is not implemented yet.")

    def __str__(self):
        return "ShowRate: type = binomial proba = {0}".format(self.estimated_proba)

    def __repr(self):
        return self.__str__()
