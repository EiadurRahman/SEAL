
import argparse
import sys

from interface.cli.cliUI import Main as cliMain


def main():

    # Only picks the interface; the CLI parser owns -h and the help text
    parser = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    parser.add_argument("--gui", action="store_true")

    args, rest = parser.parse_known_args()

    if args.gui or len(sys.argv) == 1:

        from interface.web.webUI import main_page
        from nicegui import ui

        print("[SEAL] Starting Web Interface...")

        ui.run(
            title="SEAL - File Encryption",
            host="127.0.0.1",
            port=8080,
            reload=False,
            show=True,
        )

    else:
        cliMain(rest).run()


if __name__ == "__main__":
    main()
