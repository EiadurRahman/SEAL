import queue
import tkinter as tk

from pathlib import Path
from tkinter import filedialog

from nicegui import ui, run

from utils.fileHandler import FileHandler


# ============================================================
# CONFIGURATION
# ============================================================

APP_NAME = "SEAL"
APP_VERSION = "1.0"

progress_queue = queue.Queue()


# ============================================================
# HELPERS
# ============================================================

def read_gitignore(path: Path) -> list[str]:
    """Read exclusion patterns from a .gitignore file."""

    if not path.is_file():
        return []

    with path.open("r", encoding="utf-8") as file:
        return [
            line.strip().rstrip("/")
            for line in file
            if line.strip() and not line.strip().startswith("#")
        ]


def get_exclusions(
    target: Path,
    use_gitignore: bool,
    custom_ignore: str
) -> list[str]:

    exclusions = []

    if use_gitignore:
        folder = target if target.is_dir() else target.parent
        exclusions.extend(read_gitignore(folder / ".gitignore"))

    if custom_ignore.strip():
        exclusions.extend(
            item.strip().rstrip("/")
            for item in custom_ignore.split(",")
            if item.strip()
        )

    return list(dict.fromkeys(exclusions))


def progress_callback(current: int, total: int):
    """Thread-safe progress callback."""

    progress_queue.put((current, total))


# ============================================================
# NATIVE FILE PICKERS
# ============================================================

def native_dialog(dialog_type: str):

    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)

    try:
        if dialog_type == "file":
            selected = filedialog.askopenfilename(
                title="Select file to process",
                parent=root,
            )

        else:
            selected = filedialog.askdirectory(
                title="Select directory to process",
                mustexist=True,
                parent=root,
            )

    finally:
        root.destroy()

    return selected


# ============================================================
# UI
# ============================================================

@ui.page("/")
def main_page():

    ui.colors(
        primary="#6366f1",
        secondary="#64748b",
        accent="#818cf8",
        positive="#22c55e",
        negative="#ef4444",
    )

    running = False

    # ========================================================
    # HEADER
    # ========================================================

    with ui.header().classes(
        "items-center justify-between px-6 bg-[#111827]"
    ):

        with ui.row().classes("items-center gap-2"):

            ui.icon("shield", size="28px").classes(
                "text-indigo-400"
            )

            with ui.column().classes("gap-0"):

                ui.label("SEAL").classes(
                    "text-xl font-bold tracking-widest"
                )

                ui.label("File Encryption Utility").classes(
                    "text-xs text-gray-400"
                )

        ui.badge(APP_VERSION, color="indigo")

    # ========================================================
    # MAIN CONTAINER
    # ========================================================

    with ui.column().classes(
        "w-full max-w-3xl mx-auto p-4 md:p-8 gap-5"
    ):

        ui.label("Secure your files").classes(
            "text-3xl font-bold mt-4"
        )

        ui.label(
            "Encrypt or decrypt individual files and entire directories."
        ).classes("text-gray-500")

        # ====================================================
        # OPERATION CARD
        # ====================================================

        with ui.card().classes("w-full p-5 gap-4"):

            ui.label("OPERATION").classes(
                "text-xs font-bold tracking-widest text-gray-500"
            )

            operation = ui.radio(
                {
                    "encrypt": "Encrypt",
                    "decrypt": "Decrypt",
                },
                value="encrypt",
            ).props("inline").classes("font-medium")

            ui.separator()

            # =================================================
            # TARGET SELECTION
            # =================================================

            ui.label("SELECT TARGET").classes(
                "text-xs font-bold tracking-widest text-gray-500"
            )

            target_path = ui.input(
                placeholder="No file or directory selected"
            ).classes("w-full").props("outlined readonly")

            def select_file():

                selected = native_dialog("file")

                if selected:
                    target_path.set_value(selected)

            def select_directory():

                selected = native_dialog("directory")

                if selected:
                    target_path.set_value(selected)

            def clear_selection():
                target_path.set_value("")

            with ui.row().classes("w-full gap-2"):

                ui.button(
                    "Select File",
                    icon="insert_drive_file",
                    on_click=select_file,
                ).props("outline").classes("flex-grow")

                ui.button(
                    "Select Directory",
                    icon="folder",
                    on_click=select_directory,
                ).props("outline").classes("flex-grow")

                ui.button(
                    icon="close",
                    on_click=clear_selection,
                ).props("flat round")

            ui.label(
                "Choose an individual file or an entire directory."
            ).classes("text-xs text-gray-500")

            # =================================================
            # PASSWORD
            # =================================================

            ui.separator()

            ui.label("PASSWORD").classes(
                "text-xs font-bold tracking-widest text-gray-500"
            )

            password = ui.input(
                placeholder="Enter your SEAL password",
                password=True,
                password_toggle_button=True,
            ).classes("w-full").props("outlined")

            # =================================================
            # EXCLUSIONS
            # =================================================

            ui.separator()

            ui.label("EXCLUSIONS").classes(
                "text-xs font-bold tracking-widest text-gray-500"
            )

            use_gitignore = ui.switch(
                "Use .gitignore",
                value=False,
            )

            custom_ignore = ui.input(
                placeholder="node_modules, .git, __pycache__"
            ).classes("w-full").props("outlined")

            ui.label(
                "Separate excluded file and directory names using commas."
            ).classes("text-xs text-gray-500")

            # =================================================
            # EXECUTION
            # =================================================

            ui.separator()

            execute_button = ui.button(
                "START ENCRYPTION",
                icon="lock",
            ).classes(
                "w-full py-3 font-bold"
            ).props("color=primary")

            # =================================================
            # PROGRESS
            # =================================================

            progress_container = ui.column().classes(
                "w-full gap-2"
            )

            progress_container.set_visibility(False)

            with progress_container:

                with ui.row().classes(
                    "w-full justify-between items-center"
                ):

                    progress_title = ui.label(
                        "Processing..."
                    ).classes("font-medium")

                    progress_percentage = ui.label(
                        "0%"
                    ).classes(
                        "text-sm text-indigo-400 font-bold"
                    )

                progress_bar = ui.linear_progress(
                    value=0,
                    show_value=False,
                ).classes("w-full")

                progress_details = ui.label(
                    "Waiting for operation..."
                ).classes("text-xs text-gray-500")

            # =================================================
            # STATUS
            # =================================================

            status_container = ui.column().classes(
                "w-full gap-2"
            )

            status_container.set_visibility(False)

            with status_container:

                ui.separator()

                status_label = ui.label().classes(
                    "font-medium text-sm"
                )

                status_details = ui.label().classes(
                    "text-xs text-gray-500"
                )

        # ====================================================
        # FOOTER
        # ====================================================

        with ui.row().classes(
            "w-full justify-center items-center mt-2"
        ):

            ui.label("SEAL").classes(
                "font-bold tracking-widest text-gray-500"
            )

            ui.label("•").classes("text-gray-500")

            ui.label(
                "Powered by Python & Fernet"
            ).classes("text-xs text-gray-500")

    # ========================================================
    # EXECUTION HANDLER
    # ========================================================

    async def execute():

        nonlocal running

        if running:
            return

        # ----------------------------------------------------
        # VALIDATION
        # ----------------------------------------------------

        raw_path = target_path.value.strip()
        user_password = password.value

        if not raw_path:
            ui.notify(
                "Please select a file or directory.",
                type="warning",
            )
            return

        if not user_password:
            ui.notify(
                "Password is required.",
                type="warning",
            )
            return

        target = Path(raw_path).expanduser()

        if not target.exists():
            ui.notify(
                "The selected path does not exist.",
                type="negative",
            )
            return

        if not target.is_file() and not target.is_dir():
            ui.notify(
                "Invalid target path.",
                type="negative",
            )
            return

        # ----------------------------------------------------
        # PREPARE
        # ----------------------------------------------------

        mode = operation.value

        exclusions = get_exclusions(
            target,
            use_gitignore.value,
            custom_ignore.value,
        )

        while True:
            try:
                progress_queue.get_nowait()
            except queue.Empty:
                break

        running = True

        execute_button.disable()
        operation.disable()
        target_path.disable()
        password.disable()
        use_gitignore.disable()
        custom_ignore.disable()

        execute_button.text = "PROCESSING..."

        progress_container.set_visibility(True)
        status_container.set_visibility(False)

        progress_bar.value = 0
        progress_percentage.text = "0%"

        progress_title.text = (
            "Encrypting files..."
            if mode == "encrypt"
            else "Decrypting files..."
        )

        progress_details.text = "Initializing SEAL..."

        # ----------------------------------------------------
        # PROGRESS MONITOR
        # ----------------------------------------------------

        def update_progress():

            latest = None

            while True:
                try:
                    latest = progress_queue.get_nowait()
                except queue.Empty:
                    break

            if latest is None:
                return

            current, total = latest

            if total <= 0:
                return

            percentage = min(current / total, 1.0)

            progress_bar.value = percentage

            progress_percentage.text = (
                f"{percentage * 100:.1f}%"
            )

            progress_details.text = (
                f"{current:,} / {total:,} bytes processed"
            )

        timer = ui.timer(0.1, update_progress)

        # ----------------------------------------------------
        # BACKGROUND WORKER
        # ----------------------------------------------------

        def process_files():

            handler = FileHandler(
                Passaword=user_password,
                Progress_func=progress_callback,
                Exclude=exclusions,
            )

            if mode == "encrypt":
                handler.encrypt(str(target))

            else:
                handler.decrypt(str(target))

        try:

            await run.io_bound(process_files)

            update_progress()

            progress_bar.value = 1
            progress_percentage.text = "100%"

            progress_details.text = "Operation completed."

            status_label.text = (
                "✓ Operation completed successfully."
            )

            status_label.classes(
                "text-green-500 font-medium",
                remove="text-red-500",
            )

            status_details.text = (
                f"{'Encrypted' if mode == 'encrypt' else 'Decrypted'}: "
                f"{target}"
            )

            ui.notify(
                "SEAL operation completed successfully!",
                type="positive",
            )

        except Exception as error:

            status_label.text = "✕ Operation failed."

            status_label.classes(
                "text-red-500 font-medium",
                remove="text-green-500",
            )

            status_details.text = str(error)

            ui.notify(
                f"Error: {error}",
                type="negative",
                timeout=8,
            )

        finally:

            timer.deactivate()

            running = False

            execute_button.enable()
            operation.enable()
            target_path.enable()
            password.enable()
            use_gitignore.enable()
            custom_ignore.enable()

            execute_button.text = (
                "START ENCRYPTION"
                if operation.value == "encrypt"
                else "START DECRYPTION"
            )

    # ========================================================
    # DYNAMIC OPERATION UI
    # ========================================================

    def update_operation():

        if operation.value == "encrypt":

            execute_button.text = "START ENCRYPTION"

            execute_button.props(
                "color=primary icon=lock"
            )

        else:

            execute_button.text = "START DECRYPTION"

            execute_button.props(
                "color=positive icon=lock_open"
            )

    operation.on_value_change(
        lambda _: update_operation()
    )

    execute_button.on_click(execute)


# ============================================================
# APPLICATION ENTRY POINT
# ============================================================

if __name__ in {"__main__", "__mp_main__"}:

    ui.run(
        title="SEAL - File Encryption",
        host="127.0.0.1",
        port=8080,
        reload=False,
        show=True,
    )
