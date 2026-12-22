from rich.progress import BarColumn, Progress, TaskProgressColumn, TextColumn


class ProgressReporter:
    def __init__(self):
        self._rich_progress = None
        self._rich_task = None

    def ascii_ProgressBar(self, chunk_index, total, width=30):
        if total <= 0:
            return
        pct = chunk_index * 100 // total
        filled = chunk_index * width // total
        bar = "#" * filled + "-" * (width - filled)
        end = "\n" if chunk_index >= total else ""
        print(f"\r[{bar}] {pct}%", end=end, flush=True)

    def rich_ProgressBar(self, chunk_index, total, width=30):
        if total <= 0:
            return

        if self._rich_progress is None:
            self._rich_progress = Progress(
                TextColumn("[progress.description]{task.description}"),
                BarColumn(bar_width=width),
                TaskProgressColumn(),
            )
            self._rich_progress.start()
            self._rich_task = self._rich_progress.add_task("Processing...", total=total)

        self._rich_progress.update(self._rich_task, completed=chunk_index, total=total)

        if chunk_index >= total:
            self._rich_progress.stop()
            self._rich_progress = None
            self._rich_task = None