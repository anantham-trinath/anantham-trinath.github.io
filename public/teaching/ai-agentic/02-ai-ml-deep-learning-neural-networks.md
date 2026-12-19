---
tags: [ai, machine-learning, deep-learning, neural-networks, basics]
date: 2026-12-19
---
# AI, ML, Deep Learning & Neural Networks 101

**Description:** The words everyone mixes up (AI, ML, Deep Learning, GenAI, LLM), the three ways machines learn, and how a neural network actually works, with a cricket-match neuron and a tiny network you can run in plain Python.

Before we open up ChatGPT, we need two things. First, the **words**: people use AI, ML, Deep Learning and LLM as if they mean the same thing. They don't. Second, the **building block**: almost every modern AI system, including ChatGPT, is built from one simple idea called a **neuron**, repeated millions of times.

> **In one line:** A neural network is a lot of simple "multiply, add, decide" units stacked in layers, and it learns by adjusting its numbers until its answers are right.

---

## Part A — The words everyone uses

### Boxes inside boxes

AI, Machine Learning, Deep Learning, Generative AI and LLMs are not five different things. Each one is a **smaller, more specific part** of the one around it.

![Nested boxes: AI contains machine learning, which contains deep learning, which contains generative AI, which contains large language models](/teaching/ai-agentic/images/nn-ai-map.svg)

| Term | Plain meaning | Everyday example |
|---|---|---|
| **Artificial Intelligence (AI)** | Any machine doing something that normally needs human intelligence | Chess program, Google Maps finding a route |
| **Machine Learning (ML)** | AI that **learns rules from data** instead of being told them | Gmail spam filter, UPI fraud alerts, Netflix suggestions |
| **Deep Learning (DL)** | ML that uses **neural networks with many layers** | Face ID, Google Photos finding "beach" photos, voice typing |
| **Generative AI (GenAI)** | Deep learning that **creates new content** | AI image makers, AI music, AI voices |
| **Large Language Model (LLM)** | Generative AI for **text**, trained on huge amounts of it | ChatGPT, Claude, Gemini |

So **every LLM is GenAI, every GenAI is deep learning, every deep learning system is ML, and all ML is AI.** But not the other way round: a chess program from 1997 is AI, but it is not machine learning (Lecture 1).

> **Real-life example:** "Mango" is a fruit, and a fruit is food. But not all food is fruit, and not all fruit is mango. AI → ML → DL → GenAI → LLM works the same way.

### Traditional programming vs machine learning

In **traditional programming**, a human writes the rules. In **machine learning**, the computer finds the rules by looking at examples.

![Traditional programming takes rules and data to give answers; machine learning takes data and answers to learn the rules](/teaching/ai-agentic/images/nn-programming-vs-ml.svg)

| | Traditional programming | Machine learning |
|---|---|---|
| You give it | Rules + data | Data + the right answers |
| It gives you | Answers | The rules (a **model**) |
| Spam example | `IF subject contains "lottery" THEN spam` | Show it 50,000 emails already marked spam / not spam |
| When things change | A human rewrites the rules | Retrain on new examples |

> **Real-life example:** Detecting UPI fraud with hand-written rules ("block payments above Rs 50,000 at night") catches some fraud and annoys many honest users. An ML model looks at millions of past payments marked "fraud" or "genuine" and learns patterns no human would think to write down: a new phone, an unusual city, an odd time and an unusual amount, *together*.

### Features, labels, training and testing

Machine learning has a few words you will see everywhere. Take predicting a flat's price in Hyderabad:

| Word | Meaning | Flat-price example |
|---|---|---|
| **Features** | The inputs the model looks at | Size in sq ft, area, number of bedrooms, floor |
| **Label** | The right answer for an example | The price it actually sold for |
| **Training data** | Examples the model learns from | 8,000 past sales |
| **Test data** | Examples kept aside to check it, never shown during training | 2,000 other sales |

> **Real-life example:** Training data is the **practice questions** you study. Test data is the **final exam** with new questions. Scoring 100% on practice questions you memorised proves nothing; the exam shows whether you really learned.

**Training vs inference:** *training* is when the model learns (slow, done once). *Inference* is when the trained model is used to answer (fast, done millions of times). Lecture 7 covers inference in depth.

### How a machine can learn

![Supervised learning uses labelled examples, unsupervised learning finds groups without labels, reinforcement learning learns from rewards](/teaching/ai-agentic/images/nn-three-learning.svg)

| Type | Feedback it gets | Examples |
|---|---|---|
| **Supervised** | Every example comes with the right answer (a label) | **Classification:** spam or not, cat or dog. **Regression:** house price, delivery time |
| **Unsupervised** | No answers at all; it finds structure by itself | Grouping customers by shopping habits, spotting unusual transactions |
| **Reinforcement** | A **reward** after its actions (good +1, bad −1) | Game-playing AI (AlphaGo), robots learning to walk, **RLHF** for chatbots (Lecture 4) |
| **Self-supervised** | A right answer for every example, but **made from the data itself**, with no human | **Pre-training LLMs:** hide the next word of a sentence and guess it (Lecture 4) |

> **In one line:** Supervised = a teacher with an answer key. Unsupervised = sorting things into groups on your own. Reinforcement = a puppy learning tricks with treats. Self-supervised = a book that quizzes you on its own next line.

The picture shows the three classic types. The fourth, **self-supervised learning**, is the one that made ChatGPT possible. It trains exactly like supervised learning (guess, check against the right answer, adjust), but nobody writes the answers. The data creates them: cover the next word of a real sentence, and the real word is the answer. Because no person is needed, it can use trillions of words. Lecture 4 shows how.

---

## Part B — Neural Networks 101

### From brain cell to artificial neuron

A brain cell (neuron) receives signals from other neurons. Some signals matter more than others. If the total signal is strong enough, it **fires** and passes a signal on.

In 1943, McCulloch and Pitts turned this into maths (Lecture 1). An **artificial neuron** does three things:

1. **Multiply** each input by a **weight** (how important that input is)
2. **Add** them all up, plus a **bias** (a starting push)
3. **Decide** using an **activation function** (how strongly to "fire")

```text
z      = (input1 × weight1) + (input2 × weight2) + ... + bias
output = activation(z)
```

### One neuron, worked example: should I go to the cricket match?

You are deciding whether to go to an IPL match. Three things matter: is it raining, is your friend coming, and how much is the ticket?

![A neuron multiplies each input by a weight, adds a bias, and passes the total through sigmoid to decide whether to go to the cricket match](/teaching/ai-agentic/images/nn-neuron.svg)

| Input | Value (x) | Weight (w) | x × w | Why this weight |
|---|---|---|---|---|
| Raining? | 0 (no) | −3.0 | 0.0 | Rain ruins it, a big negative |
| Friend coming? | 1 (yes) | +2.0 | +2.0 | More fun with a friend |
| Ticket price (Rs 100s) | 5 (Rs 500) | −0.5 | −2.5 | Every Rs 100 hurts a little |
| **Bias** | | | **+1.5** | You love cricket, so you start out keen |
| **Total z** | | | **+1.0** | |

Then the activation: sigmoid(1.0) = **0.731**. That is above 0.5, so the answer is **GO**.

Now it starts raining (raining = 1): z = −3.0 + 2.0 − 2.5 + 1.5 = **−2.0**, sigmoid(−2.0) = **0.119**, so **stay home**.

- **Weights are importance knobs.** A big number (positive or negative) means that input matters a lot.
- **Bias is your mood before looking at anything.** A cricket fan starts at +1.5; someone who hates crowds might start at −2.
- **Learning = finding good weights and bias.** Nobody types them in for a real network; it finds them from examples.

> **In one line:** A neuron is a weighted vote. Each input votes, weights decide whose vote counts more, and the activation turns the total into a decision.

### Activation functions: what the neuron does with its total

![Plots of the step, sigmoid, ReLU and GELU activation functions](/teaching/ai-agentic/images/nn-activations.svg)

| z | Step | Sigmoid | ReLU |
|---|---|---|---|
| −2 | 0 | 0.119 | 0 |
| −1 | 0 | 0.269 | 0 |
| 0 | 1 | 0.500 | 0 |
| 1 | 1 | 0.731 | 1 |
| 2 | 1 | 0.881 | 2 |

- **Step:** hard yes or no. The 1943 neuron and the 1958 perceptron worked like this.
- **Sigmoid:** a smooth 0-to-1 value, like a probability. We used it in the cricket example.
- **ReLU:** "negative becomes 0, positive passes through". Simple and fast, so it is very popular in deep learning.
- **GELU:** a smooth cousin of ReLU, used inside GPT (Lecture 6).

**Why do we need an activation at all?** Without it, a neuron only multiplies and adds. Stacking many "multiply and add" layers still gives just one big "multiply and add", so depth would be useless.

> **Real-life example:** "Double it, then triple it" is the same as "multiply by 6". Two steps, but no new power. The activation adds a bend (a *non-linearity*), and bends are what let a network learn curved, complicated patterns.

### Layers: input, hidden, output

One neuron can only make a simple decision. Real networks connect many neurons in **layers**:

![A network with an input layer, two hidden layers and an output layer, and one layer written as a matrix multiplication](/teaching/ai-agentic/images/nn-network.svg)

| Layer | What it does |
|---|---|
| **Input layer** | Holds the numbers you give it (pixels, prices, token vectors) |
| **Hidden layers** | Find patterns. Early layers find simple ones; later layers combine them into bigger ideas |
| **Output layer** | Gives the answer (a yes/no, a price, a score for every possible next word) |

**"Deep" learning just means many hidden layers.** GPT-3 has 96 transformer layers (Lecture 6).

> **Real-life example:** Recognising a face in a photo. The first layers spot edges and colours. Middle layers combine edges into eyes, noses and ears. Later layers combine those into "this is Priya's face". No human tells each layer what to look for; it emerges from training.

### A layer is a matrix multiplication

A layer runs **all its neurons at once**. Put each neuron's weights in a row, and the whole layer becomes one multiplication of a table of weights (a **matrix**) with the inputs. The example in the diagram above, with two neurons A and B:

```text
inputs x = [0, 1, 5]

neuron A: (0 × −3.0) + (1 × 2.0) + (5 × −0.5) + 1.5  = 1.0
neuron B: (0 ×  1.0) + (1 × 3.0) + (5 ×  0.2) − 2.0  = 2.0

layer output (before activation) = [1.0, 2.0]
```

This matters for two reasons:

- **GPUs are built for exactly this.** They can do billions of multiply-and-add operations per second, which is why AI runs on GPUs.
- **This is GPT's table of vectors.** In Lecture 3 you will see that a sentence becomes a table of numbers, one row per token. Each GPT layer multiplies that table by huge weight matrices, the same idea at a much bigger size.

### How a network learns (the short version)

At the start, all the weights are **random**, so the answers are rubbish. Learning is a loop:

1. **Guess:** run the inputs through the network
2. **Measure:** compare the guess with the right answer (the **error**, or **loss**)
3. **Nudge:** change every weight a tiny bit in the direction that reduces the error
4. **Repeat** thousands or millions of times

> **Real-life example:** Adjusting a new recipe. Too salty? Use a little less salt next time. Too bland? A little more. After many tries, it tastes right. A network does this for every weight at once, and the maths that tells it "which way, and by how much" is called **backpropagation** (Lecture 4).

### The XOR story: why one neuron is not enough

**XOR** means "exactly one of the two inputs is 1":

| Input 1 | Input 2 | XOR |
|---|---|---|
| 0 | 0 | 0 |
| 0 | 1 | 1 |
| 1 | 0 | 1 |
| 1 | 1 | 0 |

A single neuron can only draw **one straight line** to separate yes from no, and no straight line can separate these 1s from these 0s. In 1969 the book *Perceptrons* pointed this out, and funding for neural networks dried up for years (Lecture 1).

The fix is a **hidden layer**. Two hidden neurons each draw a line, and the output neuron combines them: "inside the band between the two lines = 1".

![XOR points cannot be split by one straight line, but a two-layer network learns them; real training run results](/teaching/ai-agentic/images/nn-xor.svg)

> **In one line:** More layers = the network can draw more complicated boundaries. That is the whole reason deep networks are powerful.

### Types of neural networks

The same building block (neurons in layers) is arranged in different shapes for different jobs:

| Type | Best at | Example |
|---|---|---|
| **Feed-forward network (MLP)** | Fixed-size inputs, like a row in a spreadsheet | Credit scoring, house prices |
| **CNN** (Convolutional Neural Network) | Images: slides small filters over the picture | Face ID, X-ray analysis |
| **RNN** (Recurrent Neural Network) | Sequences, one step at a time (older approach) | Early voice assistants, Google Translate's 2016 neural system |
| **Transformer** | Sequences, all at once, using **attention** | ChatGPT, Claude, Gemini (Lectures 3–6) |

Lecture 11 covers the full family of modern models: image models, video models, multimodal models and more.

---

## Part C — Hands-on: a neuron and a network in plain Python

Download **[neural_net_basics.py](/teaching/ai-agentic/code/neural_net_basics.py)**. It uses **only standard Python**: no numpy, no PyTorch, nothing to install. Run it with:

```bash
python3 neural_net_basics.py
```

### Part 1: one neuron

The neuron is exactly the formula from above: weighted sum + bias, then sigmoid.

```python
def sigmoid(z: float) -> float:
    """Squash any number into the range 0..1 (a soft yes/no)."""
    return 1 / (1 + math.exp(-z))
```

```python
def neuron(inputs: list[float], weights: list[float], bias: float) -> tuple[float, float]:
    z = sum(x * w for x, w in zip(inputs, weights)) + bias  # weighted sum + bias
    return z, sigmoid(z)                                     # activation
```

```python
WEIGHTS = [-3.0, 2.0, -0.5]
BIAS = 1.5
```

### Part 2: a 2-2-1 network learns XOR

A network with **2 inputs, 2 hidden neurons and 1 output** starts with random weights and learns XOR. Each pass through the four examples follows the learning loop: guess, measure, nudge.

```python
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
```

You don't need to follow the maths in step 3 yet. Lecture 4 explains it. Just notice the shape: **guess → measure → nudge**, repeated 10,000 times.

### The real output

```text
1. One neuron: should I go to the cricket match?
   sunny, friend coming, Rs 500     z = +1.0   sigmoid = 0.731   -> GO
   raining, friend coming, Rs 500   z = -2.0   sigmoid = 0.119   -> stay home

2. A 2-2-1 network learns XOR
   epoch     0   loss 0.2623
   epoch  2000   loss 0.0031
   epoch  4000   loss 0.0009
   epoch  6000   loss 0.0005
   epoch  8000   loss 0.0004
   epoch 10000   loss 0.0003

   input   target   prediction
   [0, 0]    0       0.019  -> 0
   [0, 1]    1       0.984  -> 1
   [1, 0]    1       0.984  -> 1
   [1, 1]    0       0.017  -> 0
```

How to read it:

- **Part 1** matches our hand calculation exactly: 0.731 → GO, 0.119 → stay home.
- **Part 2:** the loss (how wrong the network is) drops from 0.26 to 0.0003. All four XOR answers come out right. Something one neuron can never do, two layers learned by themselves.

> **Honest note:** the starting weights are random, and with some random starts the network **gets stuck**. We tried 14 seeds: 9 learned XOR, and 5 got stuck with one answer wrong (loss stuck at about 0.13). The file uses `random.seed(1)`, which works. Getting stuck in a "small valley" is a real problem in training, and Lecture 4 explains why.

### Try it yourself

1. **Change the cricket weights.** Make the friend matter more (`2.0` → `5.0`) and run it. The rainy day now gives z = +1.0 and says GO. Try `4.0` too: z lands exactly on 0, sigmoid gives exactly 0.5, and the code says "stay home" because it only goes when the value is *above* 0.5.
2. **See a stuck network.** Change `random.seed(1)` to `random.seed(3)`. The loss stops at about 0.13 and one prediction is wrong. Change it back.
3. **Add your own decision.** Add a fourth input, like "is it a weekend?", with its own weight. Remember to add a number to every input list too.

---

## Key takeaways

- **AI ⊃ ML ⊃ Deep Learning ⊃ GenAI ⊃ LLMs.** Each is a smaller part of the one around it.
- **Traditional programming:** humans write rules. **Machine learning:** the computer learns rules from examples.
- **Features** are inputs, **labels** are right answers. Test data checks if the model really learned, like an exam with new questions.
- Machines learn in three classic ways: **supervised** (answer key), **unsupervised** (find groups), **reinforcement** (rewards). A fourth, **self-supervised** (the data makes its own answer key), is how LLMs are pre-trained.
- A **neuron** = multiply by weights, add a bias, apply an activation. A **layer** = many neurons at once = a matrix multiplication.
- **Activations** add the bends that make depth useful. **Deep** = many hidden layers.
- A network **learns** by guessing, measuring the error and nudging every weight, millions of times.
- Next: GPT is a giant neural network built from exactly these pieces. In Lecture 3 we see how it turns your question into an answer, one token at a time.
