import torch
from torch.nn.utils.rnn import pad_sequence
from torch.utils.data import DataLoader, Dataset


class PumpDataset(Dataset):
    def __init__(self, recordings, labels, mean=None, std=None):
        if len(recordings) != len(labels):
            raise ValueError(f"{len(recordings)} recordings but {len(labels)} labels")
        self.recordings = [torch.tensor(r, dtype=torch.float32) for r in recordings]
        self.labels = torch.tensor(labels, dtype=torch.int64)
        if mean is None or std is None:
            everything = torch.cat(self.recordings).double()
            mean, std = everything.mean().item(), everything.std(correction=0).item()
        self.mean, self.std = mean, std

    def __len__(self):
        return len(self.recordings)

    def __getitem__(self, i):
        return (self.recordings[i] - self.mean) / self.std, self.labels[i]


def pad_batch(items):
    xs, ys = zip(*items)
    lengths = torch.tensor([len(x) for x in xs])
    X = pad_sequence(xs, batch_first=True)
    return X, torch.arange(X.shape[1])[None] < lengths[:, None], torch.stack(ys)


def make_loader(ds, batch_size, shuffle, seed=0):
    return DataLoader(ds, batch_size=batch_size, shuffle=shuffle, collate_fn=pad_batch,
                      generator=torch.Generator().manual_seed(seed))
