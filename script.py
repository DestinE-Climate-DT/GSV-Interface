import matplotlib.pyplot as plt

from gsv_retriever import GSVRetriever


request = {
        "domain": "g",
        "levtype": "pl",
        "levelist": ["1", "2"],
        "date": ["19790101", "19790102", "19790103", "19790104", "19790105", "19790106"],
        "time":  ["0000", "0600", "1200", "1800"],
        "step": "0",
        "param": ["131.128", "132.128"],
        "class": "ea",
        "type": "an",
        "stream": "oper",
        "expver": "0001"
}

interpolate = (720, 361)


def main():
    # gsv = GSVRetriever(request)  # Uncomment to request from dict
    gsv = GSVRetriever.from_yaml("request.yaml")  # Uncomment to request from YAML
    ds = gsv.request_data(interpolate)

    print(ds)
    ds.u.isel(time=0, height=0).plot()
    plt.show()
    

if __name__ == '__main__':
    main()
