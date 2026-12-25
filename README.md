# lp3

Five data studies, five algorithm programs, three Solidity contracts and a Hyperledger Fabric registry. Each is small, tested, and reported with what it really shows.

![Results page: taxi fares and spam detection](assets/screenshots/results-page.png)

[Results page](https://lp3-beta.vercel.app) | [Demo video](https://github.com/obstinix/lp3/releases/download/v2.0.0/lp3-demo.mp4)

| Folder | Contents | Needs |
|---|---|---|
| [`ml/`](ml) | Data studies with scikit-learn | Python 3.11 |
| [`algorithms/`](algorithms) | C++20 command-line programs | CMake, a C++20 compiler |
| [`contracts/`](contracts) | Solidity contracts | [Foundry](https://getfoundry.sh) |
| [`fabric/`](fabric) | Fabric chaincode and a script for the test network | Node.js 18; Docker and [fabric-samples](https://hyperledger-fabric.readthedocs.io/en/release-2.5/install.html) for the network |
| [`site/`](site) | Results page, generated from the saved results | none |

## Data studies

```bash
pip install -r requirements.txt
python -m ml            # or: python -m ml fares | spam | churn | diabetes | orders
```

Every study compares its models by cross-validation on the training part, uses the test part once for the winner, and writes a file to [`results/`](results).

| Study | Best model | Test result | For comparison |
|---|---|---|---|
| Taxi fares, 192,949 rides | Gradient boosting | Average error $1.66 | Always the median fare: $5.35 (cross-validation) |
| Spam, 4,631 emails | Linear SVM | Finds 97.3% of spam, 96.9% of alarms right | Nearest neighbours: F1 0.773 against 0.964 (cross-validation) |
| Bank customers leaving, 10,000 | Gradient boosting | Accuracy 86.9%, finds 47.9% of those who leave | Always "stays": accuracy 79.7% |
| Diabetes, 768 records | Logistic regression | ROC AUC 0.813 | Best nearest-neighbour model: 0.833 against 0.842 (cross-validation) |
| Sales orders, 2,823 lines | none | No clear groups | Three groups score 0.41; shuffled data scores 0.40 |

What to know about the data:

- **Fares.** The file is published as "Uber fares", but starts in 2009, two years before Uber opened in New York. Impossible records (outside the city, no distance, fares under $2.50, no passengers) are dropped. High fares are kept: the 8.5% above $22.25 have an average error of $5.03, against $1.35 for the rest.
- **Spam.** 541 emails are exact copies of others and are removed. Otherwise the same email can be in training and test.
- **Diabetes.** A zero in glucose, blood pressure, skin thickness, insulin or BMI means "not measured" and is treated as missing. This is a programming example, not a medical tool.
- **Orders.** The score measures how well separated the groups are. Shuffling the columns destroys any real groups, which shows how much of a score means nothing.

## Algorithms

```bash
cmake -S algorithms -B algorithms/build
cmake --build algorithms/build
```

| Program | Example | Method |
|---|---|---|
| `fibonacci` | `fibonacci 40` | Loop, O(n), and plain recursion, O(1.62ⁿ) |
| `huffman` | `huffman a:5 b:9 c:12 d:13 e:16 f:45` | Greedy merging with a heap, O(n log n) |
| `knapsack` | `knapsack 50 10:60 20:100 30:120` | Dynamic programming, O(items × capacity) |
| `nqueens` | `nqueens 8` | Backtracking |
| `quicksort` | `quicksort 10000` | Fixed and random pivot, compared by counting |

```text
$ algorithms/build/quicksort 10000
Input               last value  random value
shuffled                147104        155265
already sorted        49995000        152405
all equal             49995000      49995000
Comparisons, by the value used as pivot
```

## Contracts

```bash
cd contracts && forge test
```

- `Bank` keeps a balance per account and withstands a re-entrancy attack, which a test carries out.
- `StudentRegistry` stores structs in an array. Only the owner can change records or withdraw Ether that arrives through the fallback. Everything on a public chain is readable, so real personal data does not belong there.
- `SimpleStorage` stores one number.

They are examples. They have not been audited or deployed.

## Fabric

```bash
cd fabric/chaincode && npm ci && npm test
```

The tests run the registry against a stand-in for the ledger. `fabric/network.sh up`, `demo` and `down` use the official test network. **This script has not been run end to end**, because it needs Docker, which was not available.

## Structure

```mermaid
flowchart LR
    D[ml/data] --> M[ml] --> R[results/*.json]
    A[algorithms] --> B[site/build_data.py]
    R --> B --> J[site/data.json] --> P[results page]
```

## Tests

```bash
python -m pytest        # algorithms (built first) and data studies
```

The algorithm tests compare knapsack with every possible combination, check that Huffman codes are optimal and decodable, and compare N queens with the known counts. CI also runs the contract and chaincode tests and checks that the page matches the results.

## Data sources

The CSV files are widely shared teaching datasets: [Uber fares](https://www.kaggle.com/datasets/yasserh/uber-fares-dataset), [spam word counts](https://www.kaggle.com/datasets/balaka18/email-spam-classification-dataset-csv), [bank customers](https://www.kaggle.com/datasets/shrutimechlearn/churn-modelling), [diabetes](https://www.openml.org/d/37) and [sales orders](https://www.kaggle.com/datasets/kyanyoga/sample-sales-data). The diabetes file is identical to its source. The others were not compared.
