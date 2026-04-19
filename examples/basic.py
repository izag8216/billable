"""Basic example: track time on a project and generate a report."""

from billable.store import Store
from billable.timer import Timer

# Create a timer (uses ~/.billable/billable.db by default)
timer = Timer()

# Start tracking a project
session = timer.start("my-project", rate=5000, currency="JPY")
print(f"Started session #{session.id} for {session.project}")

# Check status
current = timer.status()
if current:
    print(f"Running: {current.project}")

# Stop the timer
stopped = timer.stop(note="example session")
if stopped:
    print(f"Stopped: {stopped.project}, duration={stopped.duration_seconds}s")

# Generate report
from billable.report import generate_report
from billable.display import show_report

store = Store()
sessions, title = generate_report(store)
show_report(sessions, title)

timer.close()
store.close()
