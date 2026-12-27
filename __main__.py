import argparse
from interface.cli.cliUI import Main as cliMain


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('--gui', action='store_true')
    args, rest = parser.parse_known_args()

    if args.gui:
        print('running web ui')
    else:
        cliMain(rest).run()


if __name__ == "__main__":
    main()