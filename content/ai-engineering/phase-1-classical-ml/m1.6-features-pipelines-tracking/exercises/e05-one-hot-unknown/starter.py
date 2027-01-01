import numpy as np


class OneHot:
    def __init__(self, min_count=1):
        self.min_count = min_count
        self.categories_ = None

    def fit(self, values):
        raise NotImplementedError

    def transform(self, values):
        raise NotImplementedError

    def fit_transform(self, values):
        raise NotImplementedError

    def feature_names(self, prefix):
        raise NotImplementedError
