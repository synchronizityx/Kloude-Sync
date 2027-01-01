"""Copy this to filters/my_filter.py, rename things, and it works on every style: --filter myfilter:amount=0.4"""

from ..plugin import Filter, Lever


class MyFilter(Filter):
    name = "myfilter"
    title = "My Filter"
    about = "One sentence saying what it does."
    levers = {"amount": Lever(0.5, 0, 1, "How strong it is")}
    presets = {"normal": {}}
    default = "normal"

    def apply(self, img, f, v):
        return img * (1 - v["amount"]) + (1 - img) * v["amount"]  # example: fade toward a negative
