from enum import Enum


class ExampleChoises(Enum):
    example = "example"

    def label(self):
        labels = {
            ExampleChoises.example: "example",
        }
        return labels[self]
