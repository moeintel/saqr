"""Finite worker shutdown. A forced exit retains dispatched/uncertain work."""
import os
import signal
from threading import Event,Timer

from saqr.controls.operations import RuntimeControl
from saqr.model_service.lifecycle import execution_owner


def shutdown_handler(database):
    """Construct only for an actual server/worker process, never a health read."""
    runtime=RuntimeControl(database);state=runtime.snapshot();owner=execution_owner(database.path)
    stopping=Event()
    def stop(signum,_frame):
        if stopping.is_set():return
        stopping.set()
        # The outer deadline applies even during a blocked provider call or
        # store. OS exit releases this process's lock; it proves no remote cancel.
        timer=Timer(state['policy']['drain_seconds'],lambda:os._exit(128+signum))
        timer.daemon=True;timer.start()
        try:runtime.request_shutdown(owner)
        except Exception:
            # A blocked store cannot safely admit subsequent work in this process.
            # Other processes cannot observe an unwritten drain; external stop
            # coordination remains required and is reported in the runbook.
            os.write(2,b'Saqr shutdown could not persist drain state; stop all writers and inspect retained work.\n')
    return stopping,stop


def install_worker_shutdown(database):
    stopping,stop=shutdown_handler(database)
    signal.signal(signal.SIGTERM,stop);signal.signal(signal.SIGINT,stop)
    return stopping
