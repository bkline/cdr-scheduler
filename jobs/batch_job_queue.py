"""Launch any batch jobs awaiting processing.
"""

from pathlib import Path
from subprocess import Popen
from .base_job import Job
from cdr import BASEDIR, PYTHON
from cdrbatch import ST_QUEUED, ST_INITIATING, PROC_DAEMON, sendSignal
from cdrapi import db


class Sweeper(Job):

    LOGNAME = "batch-job-queue"
    SUPPORTED_PARAMETERS = set()  # no parameter options are accepted

    def run(self):
        """Launch any batch jobs which are in the queue."""

        conn = db.connect(user="CdrPublishing")
        cursor = conn.cursor()
        query = db.Query("batch_job", "id", "command")
        query.where(query.Condition("status", ST_QUEUED))
        for job in query.execute(cursor).fetchall():
            command = job.command
            if not Path(command).is_absolute():
                command = f"{BASEDIR}/{command}"
            args = conn, job.id, ST_INITIATING, PROC_DAEMON
            sendSignal(*args)
            conn.commit()
            if command.endswith(".py"):
                args = PYTHON, command, str(job.id)
            else:
                args = command, str(job.id)
            Popen(args)
            self.logger.info("processed %s", args)
