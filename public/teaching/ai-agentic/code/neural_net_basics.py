"""
neural_net_basics.py — a single neuron, then a tiny neural network that learns XOR.

Pure Python: no numpy, no torch. Run it anywhere with:   python3 neural_net_basics.py
"""
import math
import random


def sigmoid(z: float) -> float:
    """Squash any number into the range 0..1 (a soft yes/no)."""
    return 1 / (1 + math.exp(-z))


# ---------------------------------------------------------------- 1. one neuron
def neuron(inputs: list[float], weights: list[float], bias: float) -> tuple[float, float]:
    z = sum(x * w for x, w in zip(inputs, weights)) + bias  # weighted sum + bias
    return z, sigmoid(z)                                     # activation


# Should I go to the cricket match?
#   inputs : raining? (1 = yes), friend coming? (1 = yes), ticket price (in Rs 100s)
#   weights: rain hurts a lot, a friend helps, every Rs 100 hurts a little
#   bias   : I love cricket, so I start out keen
WEIGHTS = [-3.0, 2.0, -0.5]
BIAS = 1.5

print("1. One neuron: should I go to the cricket match?")
for label, inputs in [("sunny, friend coming, Rs 500", [0, 1, 5]),
                      ("raining, friend coming, Rs 500", [1, 1, 5])]:
    z, p = neuron(inputs, WEIGHTS, BIAS)
    print(f"   {label:32} z = {z:+.1f}   sigmoid = {p:.3f}   -> {'GO' if p > 0.5 else 'stay home'}")


# ---------------------------------------------------------------- 2. a tiny network learns XOR
# XOR: output 1 only when exactly one input is 1. A single neuron cannot learn this.
DATA = [([0, 0], 0), ([0, 1], 1), ([1, 0], 1), ([1, 1], 0)]

random.seed(1)  # fixed seed: same result every run (some seeds get stuck, see the lecture)
w_hidden = [[random.uniform(-1, 1) for _ in range(2)] for _ in range(2)]  # 2 hidden neurons x 2 inputs
b_hidden = [0.0, 0.0]
w_out = [random.uniform(-1, 1) for _ in range(2)]                           # 1 output neuron x 2 hidden
b_out = 0.0
LEARNING_RATE = 0.5


def forward(x: list[int]) -> tuple[list[float], float]:
    """Input -> hidden layer (2 neurons) -> output neuron."""
    h = [sigmoid(w_hidden[j][0] * x[0] + w_hidden[j][1] * x[1] + b_hidden[j]) for j in range(2)]
    y = sigmoid(w_out[0] * h[0] + w_out[1] * h[1] + b_out)
    return h, y


print("\n2. A 2-2-1 network learns XOR")
for epoch in range(10001):
    total_loss = 0.0
    for x, target in DATA:
        h, y = forward(x)                       # 1. guess
        error = y - target
        total_loss += error ** 2                # 2. measure how wrong (squared error)

        # 3. work out which way to nudge each weight (backpropagation, Lecture 4)
        d_out = error * y * (1 - y)
        d_hidden = [d_out * w_out[j] * h[j] * (1 - h[j]) for j in range(2)]

        # 4. nudge every weight a little bit "downhill"
        for j in range(2):
            w_out[j] -= LEARNING_RATE * d_out * h[j]
            for i in range(2):
                w_hidden[j][i] -= LEARNING_RATE * d_hidden[j] * x[i]
            b_hidden[j] -= LEARNING_RATE * d_hidden[j]
        b_out -= LEARNING_RATE * d_out

    if epoch % 2000 == 0:
        print(f"   epoch {epoch:5d}   loss {total_loss / len(DATA):.4f}")

print("\n   input   target   prediction")
for x, target in DATA:
    _, y = forward(x)
    print(f"   {x}    {target}       {y:.3f}  -> {round(y)}")
