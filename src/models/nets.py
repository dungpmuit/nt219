"""MLP nông và 1D-CNN nhỏ cho đầu vào (batch, số mẫu). Đầu ra là logit của lớp B."""
import torch
from torch import nn


def mlp(n_in, hidden, dropout):
    return nn.Sequential(nn.Linear(n_in, hidden), nn.BatchNorm1d(hidden), nn.ReLU(), nn.Dropout(dropout), nn.Linear(hidden, 1), nn.Flatten(0))


def cnn(n_in, filters, dropout):
    """3 khối conv-BN-ReLU-avgpool, giữ vị trí thời gian tới lớp tuyến tính cuối."""
    layers, c, n = [nn.Unflatten(1, (1, n_in))], 1, n_in
    for i, k in enumerate((11, 11, 11)):
        out = filters * 2 ** i
        layers += [nn.Conv1d(c, out, k, padding=k // 2), nn.BatchNorm1d(out), nn.ReLU(), nn.AvgPool1d(4 if i == 0 else 2)]
        c, n = out, n // (4 if i == 0 else 2)
    return nn.Sequential(*layers, nn.Flatten(), nn.Dropout(dropout), nn.Linear(c * n, 1), nn.Flatten(0))


def count(model):
    return sum(p.numel() for p in model.parameters())


def cnn_head(n_in, filters, dropout, hidden=64):
    """v1: hai khối conv-BN-ReLU-avgpool(2) rồi một lớp ẩn, để kết hợp được các vùng xa nhau trên trace."""
    return nn.Sequential(
        nn.Unflatten(1, (1, n_in)),
        nn.Conv1d(1, filters, 11, padding=5), nn.BatchNorm1d(filters), nn.ReLU(), nn.AvgPool1d(2),
        nn.Conv1d(filters, 2 * filters, 11, padding=5), nn.BatchNorm1d(2 * filters), nn.ReLU(), nn.AvgPool1d(2),
        nn.Flatten(), nn.Dropout(dropout), nn.Linear(2 * filters * (n_in // 4), hidden), nn.BatchNorm1d(hidden), nn.ReLU(),
        nn.Dropout(dropout), nn.Linear(hidden, 1), nn.Flatten(0))
