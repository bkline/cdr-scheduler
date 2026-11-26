"""Launch publishing jobs awaiting processing.
"""

from subprocess import Popen
from cdr import BASEDIR, PYTHON
from cdrapi import db
from .base_job import Job


class Sweeper(Job):
    """Implements subclass to check for queued publishing jobs.
    """

    LOGNAME = "publish"
    PUBSCRIPT = f"{BASEDIR}/Publishing/Publish.py"
    SUPPORTED_PARAMETERS = {}

    def run(self):
        """Launch any publishing jobs which are in the queue.

        Make sure we don't do any real work if not on a Windows server.
        """

        conn = db.connect(user="CdrPublishing")
        cursor = conn.cursor()
        query = db.Query("pub_proc", "id", "pub_subset")
        query.where("status = 'Ready'")
        rows = query.execute(cursor).fetchall()
        if rows:
            cursor.execute("""\
                UPDATE pub_proc
                   SET status = 'Started'
                 WHERE status = 'Ready'""")
            conn.commit()
        for job_id, pub_subset in rows:
            self.logger.info("starting job %d (%s)", job_id, pub_subset)
            args = PYTHON, self.PUBSCRIPT, str(job_id)
            Popen(args)
            self.logger.info("Popen(%s()", args)


if __name__ == "__main__":
    """Enable command-line testing."""
    Sweeper(None, "Publishing Queue").run()
