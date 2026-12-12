import asyncio
import threading
import queue

from . import utils


class DownloadThreadPool:
    def __init__(self) -> None:
        self.workers_count = 0
        self.task_queue = queue.Queue()
        self.running_tasks = set()
        self._lock = threading.Lock()

        default_max_workers = 5
        max_workers: int = default_max_workers
        self.max_worker = max_workers

    def submit(self, task, task_id):
        with self._lock:
            if task_id in self.running_tasks:
                return "Existing"
            self.running_tasks.add(task_id)
        self.task_queue.put((task, task_id))
        return self._adjust_worker_count()

    def _adjust_worker_count(self):
        with self._lock:
            if self.workers_count >= self.max_worker:
                return "Waiting"
            self.workers_count += 1
        self._start_worker()
        return "Running"

    def _start_worker(self):
        t = threading.Thread(target=self._worker, daemon=True)
        try:
            t.start()
        except Exception:
            with self._lock:
                self.workers_count -= 1
            raise

    def _worker(self):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        worker_registered = True

        try:
            while True:
                try:
                    task, task_id = self.task_queue.get(timeout=5)
                except queue.Empty:
                    with self._lock:
                        if self.task_queue.empty():
                            self.workers_count -= 1
                            worker_registered = False
                            break
                    continue

                try:
                    loop.run_until_complete(task(task_id))
                except Exception as e:
                    utils.print_error(f"worker run error: {str(e)}")
                finally:
                    with self._lock:
                        self.running_tasks.discard(task_id)
                    self.task_queue.task_done()
        finally:
            asyncio.set_event_loop(None)
            loop.close()
            if worker_registered:
                with self._lock:
                    self.workers_count -= 1
