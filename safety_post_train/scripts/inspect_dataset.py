
from datasets import load_dataset


DATASET_NAME = "PKU-Alignment/PKU-SafeRLHF-10K"


def main() -> None:
    dataset = load_dataset(DATASET_NAME)

    print(dataset)
    print("\nColumns:")
    print(dataset["train"].column_names)

    print("\nNumber of rows:")
    print(len(dataset["train"]))

    print("\nFirst row:")
    row = dataset["train"][0]

    for key, value in row.items():
        if isinstance(value, str):
            print(f"\n{key}:")
            print(value[:500])
        else:
            print(f"\n{key}: {value}")


if __name__ == "__main__":
    main()