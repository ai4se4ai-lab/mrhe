"""jobqueue: a priority job queue with deadlines, retries, exponential backoff and rate limiting."""

NAME = "jobqueue"

FILES = {
"jobqueue/__init__.py": '''"""A deterministic job scheduler (time is passed in explicitly)."""
from .api import submit, run_until, pending, failed_jobs, throughput
''',

"jobqueue/job.py": '''"""Jobs and their states."""


class Job:
    def __init__(self, name, priority=0, deadline=None, max_retries=2, cost=1):
        if priority < 0:
            raise ValueError("priority must be non-negative")
        self.name = name
        self.priority = priority
        self.deadline = deadline
        self.max_retries = max_retries
        self.cost = cost
        self.attempts = 0
        self.ready_at = 0
        self.state = "pending"

    def expired(self, now):
        return self.deadline is not None and now > self.deadline

    def __repr__(self):
        return f"Job({self.name!r}, p={self.priority})"
''',

"jobqueue/heap.py": '''"""Ordering of ready jobs: highest priority first, then earliest deadline, then submission order."""
import heapq
import itertools

_counter = itertools.count()


def key(job):
    deadline = job.deadline if job.deadline is not None else float("inf")
    return (-job.priority, deadline, job.seq)


class ReadyHeap:
    def __init__(self):
        self.items = []

    def push(self, job):
        if not hasattr(job, "seq"):
            job.seq = next(_counter)
        heapq.heappush(self.items, (key(job), job.seq, job))

    def pop(self):
        return heapq.heappop(self.items)[2]

    def __len__(self):
        return len(self.items)
''',

"jobqueue/backoff.py": '''"""Retry delays."""

BASE = 2
CAP = 60


def delay(attempt):
    """Delay before retry number `attempt` (1-based): 2, 4, 8, ... capped at 60."""
    return min(CAP, BASE ** attempt)


def should_retry(job):
    return job.attempts <= job.max_retries
''',

"jobqueue/limiter.py": '''"""Token-bucket rate limiting per time unit."""


class Limiter:
    def __init__(self, rate):
        if rate <= 0:
            raise ValueError("rate must be positive")
        self.rate = rate
        self.tokens = rate
        self.last = 0

    def refill(self, now):
        if now > self.last:
            self.tokens = min(self.rate, self.tokens + (now - self.last) * self.rate)
            self.last = now

    def take(self, now, cost=1):
        self.refill(now)
        if self.tokens >= cost:
            self.tokens -= cost
            return True
        return False
''',

"jobqueue/scheduler.py": '''"""The scheduling loop."""
from .backoff import delay, should_retry
from .heap import ReadyHeap
from .limiter import Limiter


class Scheduler:
    def __init__(self, rate=10):
        self.waiting = []
        self.limiter = Limiter(rate)
        self.done, self.failed, self.log = [], [], []

    def add(self, job):
        self.waiting.append(job)

    def ready(self, now):
        heap = ReadyHeap()
        keep = []
        for job in self.waiting:
            if job.expired(now):
                job.state = "expired"
                self.failed.append(job)
            elif job.ready_at <= now:
                heap.push(job)
            else:
                keep.append(job)
        self.waiting = keep
        return heap

    def step(self, now, outcome):
        heap = self.ready(now)
        ran = []
        while len(heap):
            job = heap.pop()
            if not self.limiter.take(now, job.cost):
                self.waiting.append(job)
                continue
            job.attempts += 1
            ok = outcome(job, now)
            ran.append(job.name)
            if ok:
                job.state = "done"
                self.done.append(job)
            elif should_retry(job):
                job.ready_at = now + delay(job.attempts)
                self.waiting.append(job)
            else:
                job.state = "failed"
                self.failed.append(job)
        self.log.append((now, ran))
        return ran
''',

"jobqueue/api.py": '''"""Public API."""
from .job import Job
from .scheduler import Scheduler


def submit(scheduler, name, priority=0, deadline=None, max_retries=2, cost=1):
    job = Job(name, priority, deadline, max_retries, cost)
    scheduler.add(job)
    return job


def run_until(scheduler, end, outcome=lambda job, now: True):
    """Run steps at times 0..end and return the names of jobs run at each time."""
    return [scheduler.step(t, outcome) for t in range(end + 1)]


def pending(scheduler):
    return sorted(j.name for j in scheduler.waiting)


def failed_jobs(scheduler):
    return sorted((j.name, j.state) for j in scheduler.failed)


def throughput(scheduler):
    """Completed jobs per elapsed time unit."""
    if not scheduler.log:
        return 0.0
    elapsed = scheduler.log[-1][0] - scheduler.log[0][0] + 1
    return len(scheduler.done) / elapsed
''',
}

_SRC = ("from jobqueue.api import submit, run_until, pending, failed_jobs, throughput\n"
        "from jobqueue.scheduler import Scheduler\n")


def _t(name, body):
    return (name, _SRC + body.strip("\n"))


TESTS = [
    _t("test_priority", r"""
s = Scheduler()
submit(s, 'low', 1)
submit(s, 'high', 5)
assert run_until(s, 0)[0] == ['high', 'low']
"""),
    _t("test_fifo_ties", r"""
s = Scheduler()
for n in ['a', 'b', 'c']:
    submit(s, n, 1)
assert run_until(s, 0)[0] == ['a', 'b', 'c']
"""),
    _t("test_deadline_order", r"""
s = Scheduler()
submit(s, 'late', 1, deadline=9)
submit(s, 'soon', 1, deadline=3)
assert run_until(s, 0)[0] == ['soon', 'late']
"""),
    _t("test_retry_delay", r"""
s = Scheduler()
submit(s, 'j', max_retries=1)
calls = []
def outcome(job, now):
    calls.append(now)
    return now >= 2
run_until(s, 5, outcome)
assert calls == [0, 2]
"""),
    _t("test_backoff_growth", r"""
from jobqueue.backoff import delay
assert [delay(a) for a in (1, 2, 3)] == [2, 4, 8] and delay(10) == 60
"""),
    _t("test_retries_exhausted", r"""
s = Scheduler()
submit(s, 'j', max_retries=2)
calls = []
run_until(s, 40, lambda job, now: calls.append(now) or False)
assert len(calls) == 3 and failed_jobs(s) == [('j', 'failed')]
"""),
    _t("test_no_retry", r"""
s = Scheduler()
submit(s, 'j', max_retries=0)
calls = []
run_until(s, 10, lambda job, now: calls.append(now) or False)
assert calls == [0]
"""),
    _t("test_expired", r"""
s = Scheduler(rate=1)
submit(s, 'a', 5)
submit(s, 'b', 1, deadline=0)
submit(s, 'c', 1)
run_until(s, 3)
assert ('b', 'expired') in failed_jobs(s)
"""),
    _t("test_deadline_inclusive", r"""
s = Scheduler(rate=1)
submit(s, 'a', 5)
submit(s, 'b', 1, deadline=1)
assert run_until(s, 1) == [['a'], ['b']]
"""),
    _t("test_rate_limit", r"""
s = Scheduler(rate=2)
for n in 'abcde':
    submit(s, n)
assert run_until(s, 2) == [['a', 'b'], ['c', 'd'], ['e']]
"""),
    _t("test_cost", r"""
s = Scheduler(rate=3)
submit(s, 'big', 2, cost=3)
submit(s, 'small', 1, cost=1)
assert run_until(s, 1) == [['big'], ['small']]
"""),
    _t("test_pending", r"""
s = Scheduler(rate=1)
for n in 'cab':
    submit(s, n)
run_until(s, 0)
assert pending(s) == ['a', 'b']
"""),
    _t("test_throughput", r"""
s = Scheduler(rate=1)
for n in 'abcd':
    submit(s, n)
run_until(s, 3)
assert throughput(s) == 1.0
"""),
    _t("test_negative_priority", r"""
s = Scheduler()
try:
    submit(s, 'x', -1)
except ValueError:
    pass
else:
    raise AssertionError('negative priority accepted')
"""),
    _t("test_bad_rate", r"""
try:
    Scheduler(rate=0)
except ValueError:
    pass
else:
    raise AssertionError('zero rate accepted')
"""),
]

PUBLIC = ["test_priority", "test_rate_limit", "test_bad_rate", "test_pending"]

FAULTS = [
    {"id": "priority-order", "kind": "wrong-sign",
     "issue": "run_until() runs low-priority jobs first: with jobs 'low' (priority 1) and 'high' (priority 5) the first step runs ['low', 'high'].",
     "edits": [("jobqueue/heap.py", "    return (-job.priority, deadline, job.seq)", "    return (job.priority, deadline, job.seq)")]},
    {"id": "deadline-tiebreak", "kind": "missing-term",
     "issue": "Among jobs of equal priority, run_until() does not run the job with the earliest deadline first.",
     "edits": [("jobqueue/heap.py", "    return (-job.priority, deadline, job.seq)", "    return (-job.priority, job.seq)")]},
    {"id": "fifo", "kind": "wrong-key",
     "issue": "Jobs with equal priority and no deadline are run in reverse submission order: ['c', 'b', 'a'] instead of ['a', 'b', 'c'].",
     "edits": [("jobqueue/heap.py", "    return (-job.priority, deadline, job.seq)", "    return (-job.priority, deadline, -job.seq)")]},
    {"id": "backoff-base", "kind": "off-by-one",
     "issue": "A failed job is retried one time unit too late: the documented first retry delay is 2, but run_until() retries at time 4.",
     "edits": [("jobqueue/backoff.py", "    return min(CAP, BASE ** attempt)", "    return min(CAP, BASE ** (attempt + 1))")]},
    {"id": "retry-count", "kind": "off-by-one",
     "issue": "A job submitted with max_retries=0 is still retried once after it fails; run_until() calls it twice.",
     "edits": [("jobqueue/backoff.py", "    return job.attempts <= job.max_retries", "    return job.attempts <= job.max_retries + 1")]},
    {"id": "deadline-boundary", "kind": "boundary",
     "issue": "A job whose deadline is 1 is dropped as expired at time 1; the deadline should be inclusive.",
     "edits": [("jobqueue/job.py", "        return self.deadline is not None and now > self.deadline", "        return self.deadline is not None and now >= self.deadline")]},
    {"id": "refill", "kind": "missing-step",
     "issue": "With Scheduler(rate=2) and five jobs, run_until(s, 2) runs ['a', 'b'] at time 0 and then nothing; the rate limit never recovers.",
     "edits": [("jobqueue/limiter.py", "        self.refill(now)\n", "")]},
    {"id": "cost-ignored", "kind": "missing-argument",
     "issue": "Expensive jobs are not rate limited correctly: a job with cost=3 and a job with cost=1 both run at time 0 under rate 3.",
     "edits": [("jobqueue/scheduler.py", "            if not self.limiter.take(now, job.cost):", "            if not self.limiter.take(now):")]},
    {"id": "throughput-elapsed", "kind": "off-by-one",
     "issue": "throughput() returns 1.33 for four jobs completed one per time unit at times 0 to 3; it should be 1.0.",
     "edits": [("jobqueue/api.py", "    elapsed = scheduler.log[-1][0] - scheduler.log[0][0] + 1", "    elapsed = scheduler.log[-1][0] - scheduler.log[0][0]")]},
    {"id": "validation-ml", "kind": "missing-validation",
     "issue": "Invalid arguments are accepted silently: submit(s, 'x', -1) creates a job with negative priority, and Scheduler(rate=0) creates a scheduler that never runs anything. Both should raise ValueError.",
     "edits": [("jobqueue/job.py", "        if priority < 0:\n            raise ValueError(\"priority must be non-negative\")\n", ""),
               ("jobqueue/limiter.py", "        if rate <= 0:\n            raise ValueError(\"rate must be positive\")\n", "")]},
]
