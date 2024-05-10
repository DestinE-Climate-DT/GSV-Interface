import sys

import healpy as hp
import matplotlib.pyplot as plt

from gsv import GSVRetriever


def main():

    # Read with GSV
    request = sys.argv[1]
    gsv = GSVRetriever(logging_level="DEBUG")
    gsv.request_data(request, use_stream_iterator=True)

    # Plot first timestep with healpy
    values = gsv.ds["2t"].isel(time=0).values
    hp.visufunc.mollview(map=values, flip="geo", nest=True)
    plt.show()


if __name__ == '__main__':
    main()
