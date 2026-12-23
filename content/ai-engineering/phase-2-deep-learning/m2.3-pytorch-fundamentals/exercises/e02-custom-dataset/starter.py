import torch
from torch.utils.data import DataLoader, Dataset


class PumpDataset(Dataset):
    def __init__(self, recordings, labels, mean=None, std=None):
        raise NotImplementedError

    def __len__(self):
        raise NotImplementedError

    def __getitem__(self, i):
        raise NotImplementedError


def pad_batch(items):
    raise NotImplementedError


def make_loader(ds, batch_size, shuffle, seed=0):
    raise NotImplementedError
