import json
import sys


def top_pair(ids):
    counts = {}
    for pair in zip(ids, ids[1:]):
        counts[pair] = counts.get(pair, 0) + 1
    # A dict keeps its keys in the order they were added, and max() returns
    # the first key with the highest count. So a tie goes to the pair that
    # appears first.
    return max(counts, key=counts.get)


def merge(ids, pair, new_id):
    merged = []
    i = 0
    while i < len(ids):
        if i + 1 < len(ids) and (ids[i], ids[i + 1]) == pair:
            merged.append(new_id)
            i += 2
        else:
            merged.append(ids[i])
            i += 1
    return merged


def train(text, num_merges):
    ids = list(text.encode("utf-8"))
    merges = []
    for i in range(num_merges):
        pair = top_pair(ids)
        ids = merge(ids, pair, 256 + i)
        merges.append(pair)
    return merges


def encode(text, merges):
    ids = list(text.encode("utf-8"))
    ranks = {tuple(pair): rank for rank, pair in enumerate(merges)}
    while True:
        # Pairs that aren't in the list get an infinite rank, so one of them
        # is only chosen when no learned pair is left.
        pair = min(
            zip(ids, ids[1:]),
            key=lambda pair: ranks.get(pair, float("inf")),
            default=None,
        )
        if pair not in ranks:
            return ids
        ids = merge(ids, pair, 256 + ranks[pair])


def decode(ids, merges):
    vocab = [bytes([value]) for value in range(256)]
    for left, right in merges:
        vocab.append(vocab[left] + vocab[right])
    # A character's bytes can be spread over several tokens, so join all of
    # them before decoding.
    data = b"".join(vocab[id] for id in ids)
    return data.decode("utf-8", errors="replace")


def main():
    command = sys.argv[1]
    if command == "bytes":
        with open(sys.argv[2], "rb") as f:
            data = f.read()
        print(json.dumps(list(data)))
    elif command == "top-pair":
        with open(sys.argv[2]) as f:
            ids = json.load(f)
        print(json.dumps(top_pair(ids)))
    elif command == "merge":
        with open(sys.argv[2]) as f:
            ids = json.load(f)
        # sys.argv[3] is "--pair", and sys.argv[4] looks like "1,2".
        left, right = sys.argv[4].split(",")
        print(json.dumps(merge(ids, (int(left), int(right)), 256)))
    elif command == "train":
        # newline="" stops Python from turning "\r\n" into "\n".
        with open(sys.argv[2], encoding="utf-8", newline="") as f:
            text = f.read()
        # sys.argv[3] is "--num-merges", and sys.argv[4] is the count.
        print(json.dumps(train(text, int(sys.argv[4]))))
    elif command == "encode":
        # newline="" stops Python from turning "\r\n" into "\n".
        with open(sys.argv[2], encoding="utf-8", newline="") as f:
            text = f.read()
        # sys.argv[3] is "--merges", and sys.argv[4] is the file's path.
        with open(sys.argv[4]) as f:
            merges = json.load(f)
        print(json.dumps(encode(text, merges)))
    elif command == "decode":
        with open(sys.argv[2]) as f:
            ids = json.load(f)
        # sys.argv[3] is "--merges", and sys.argv[4] is the file's path.
        with open(sys.argv[4]) as f:
            merges = json.load(f)
        print(json.dumps(decode(ids, merges)))
    else:
        raise RuntimeError(f"Unknown command {command}")


if __name__ == "__main__":
    main()
