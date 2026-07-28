# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
from util import clean, load


def main():
    data = load("db")
    return render(clean(data))


def render(data):
    return str(data)
