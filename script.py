import matplotlib.pyplot as plt

from gsv_retriever import GSVRetriever


interpolate = (720, 360)


def main():
    gsv = GSVRetriever.from_yaml("request.yaml")  # Uncomment to request from YAML
    ds = gsv.request_data(interpolate)

    print(ds)
    print(f"Used weights: {gsv.weights.keys()}")
    variable = list(ds.data_vars)[0]
    ds[variable].isel(time=0, height=0).plot()
    plt.show()
    

if __name__ == '__main__':
    main()
