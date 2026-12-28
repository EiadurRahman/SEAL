
import argparse

from interface.cli.cliUI import Main as cliMain


def main():

    parser = argparse.ArgumentParser(
        description="SEAL - Secure File Encryption Utility"
    )

    parser.add_argument(
        "--gui",
        action="store_true",
        help="Launch SEAL Web Interface"
    )

    args, rest = parser.parse_known_args()

    if args.gui:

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
