import argparse
from pathlib import Path
import yaml


def parse_args(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("-r", "--repo-path", help="Path to the Data Portfolio repository")
    return parser.parse_args(argv)


def scan_portfolios(repo_path):
    return list((Path(repo_path) / "portfolios").glob("*/portfolio.yaml"))


def scan_grids(repo_path):
    return list((Path(repo_path) / "portfolios").glob("*/grids.yaml"))

def get_portfolio_variables(portfolio):
    # Initialize empty set
    param_ids = set()

    with open(portfolio, 'r') as f:
        portfolio = yaml.safe_load(f)

    # Check all models and create a common set
    for model, profiles in portfolio.items():
        model_params = {str(v) for profile in profiles for v in profile["variables"]}
        param_ids = param_ids.union(model_params)
    
    return param_ids


def get_portfolio_grids(grids_files):
    portfolio_grids = set()

    for file in grids_files:
        with open(file, 'r') as f:
            grids_config = yaml.safe_load(f)
            local_horizontal_grids = set(
                std_name
                for inner in grids_config.values()
                for grid, std_name in inner.items()
                if "horizontal" in grid
                )
            portfolio_grids = portfolio_grids.union(local_horizontal_grids)
    
    return portfolio_grids


def get_gsv_allowed_variables():
    GSV_VAR_DATABASE = "/home/igonzal1/Workspace/gsv_interface/gsv/requests/shortname_to_paramid.yaml"

    with open(GSV_VAR_DATABASE, 'r') as f:
        mapping = yaml.safe_load(f)

    return set(mapping.values())    


def get_dqc_allowed_variables():
    DQC_VAR_DATABASE = "/home/igonzal1/Workspace/gsv_interface/gsv/dqc/profiles/config/variables.yaml"

    with open(DQC_VAR_DATABASE, 'r') as f:
        dqc_vars = yaml.safe_load(f)

    return {str(paramid) for paramid in dqc_vars.keys()}


def get_dqc_allowed_grids():
    DQC_GRIDS_DATABASE = "/home/igonzal1/Workspace/gsv_interface/gsv/dqc/profiles/config/grid_mapping.yaml"
    
    with open(DQC_GRIDS_DATABASE, 'r') as f:
        grid_mapping = yaml.safe_load(f)

    return set(grid_mapping)


def check_portfolio_compatibility(portfolio, gsv_vars, dqc_vars):
    print("------------------------")
    print(f"Checking portfolio: {portfolio.parent.name}")

    portfolio_vars = get_portfolio_variables(portfolio)

    print("Variables not recognised by GSV:")
    print(list(portfolio_vars - gsv_vars))

    print("Variables not recognised by DQC:")
    print(list(portfolio_vars - dqc_vars))


def check_grid_compatibility(portfolio_grids, dqc_grids):
    print("------------------------")
    print("Checking compatibility of horizontal grids")

    print("Grids not recognized by DQC")
    print(list(portfolio_grids - dqc_grids))


def main(argv=None):
    args = parse_args(argv)
    repo_path = args.repo_path

    # Scan portfolios and grids
    portfolios = scan_portfolios(repo_path)
    grids_files = scan_grids(repo_path)

    # Read GSV and DQC allowed vars
    gsv_vars = get_gsv_allowed_variables()
    dqc_vars = get_dqc_allowed_variables()

    # Read portfolio and DQC grids config
    portfolio_grids = get_portfolio_grids(grids_files)
    dqc_grids = get_dqc_allowed_grids()

    for portfolio in portfolios:
        check_portfolio_compatibility(portfolio, gsv_vars, dqc_vars)

    check_grid_compatibility(portfolio_grids, dqc_grids)

if __name__ == '__main__':
    main()