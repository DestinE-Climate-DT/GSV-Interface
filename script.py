from gsv.retriever import GSVRetriever


def main():
    gsv = GSVRetriever()  # Uncomment to request from YAML
    ds = gsv.request_data("request.yaml")

    print(ds)


if __name__ == '__main__':
    main()
