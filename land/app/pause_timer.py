"""Pause Timer — Background countdown that forces status reports every 5 minutes.

Usage:
    from pause_timer import PauseTimer
    timer = PauseTimer(interval_seconds=300)  # 5 minutes
    timer.start_task("scraping_wake_county")
    
    for item in items:
        timer.check_pause()  # Will raise PauseException if 5 min elapsed
        process(item)
    
    timer.end_task()

Or as a decorator:
    @pause_timer.enforce(max_minutes=5)
    def long_running_function():
        ...

Or as a context manager:
    with PauseTimer(task_name="ingestion"):
        run_ingestion()
"""

import json
import os
import signal
import sys
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Optional


# Global trigger file path — checked by agent code
TRIGGER_FILE = Path(__file__).parent.parent / ".pause_triggered"
REPORT_FILE = Path(__file__).parent.parent / ".pause_report.json"


class PauseException(Exception):
    """Raised when 5-minute pause is triggered."""
    
    def __init__(self, elapsed_seconds: float, task_name: str, progress: dict):
        self.elapsed_seconds = elapsed_seconds
        self.task_name = task_name
        self.progress = progress
        super().__init__(
            f"⏸️ PAUSE TRIGGERED: {task_name} ran for {elapsed_seconds:.0f}s. "
            f"Progress: {progress}. Report required before continuing."
        )


class PauseTimer:
    """Background timer that enforces 5-minute pause reports."""

    def __init__(self, interval_seconds: float = 300.0, auto_report: bool = True):
        """
        Args:
            interval_seconds: Time between forced pauses (default 300 = 5 min)
            auto_report: If True, auto-generates report on pause
        """
        self.interval = interval_seconds
        self.auto_report = auto_report
        self._start_time: Optional[float] = None
        self._task_name: str = "unnamed"
        self._progress: dict = {}
        self._timer: Optional[threading.Timer] = None
        self._paused: bool = False
        self._lock = threading.Lock()

    def start_task(self, task_name: str, progress: dict = None):
        """Start a new task and begin the countdown."""
        with self._lock:
            self._task_name = task_name
            self._start_time = time.time()
            self._progress = progress or {}
            self._paused = False
            self._clear_trigger()
            self._schedule_timer()
            
        print(f"⏱️  Timer started: '{task_name}' | Pause in {self.interval:.0f}s", file=sys.stderr)

    def update_progress(self, **kwargs):
        """Update progress metrics (call periodically during task)."""
        with self._lock:
            self._progress.update(kwargs)

    def check_pause(self):
        """Check if pause was triggered. Call frequently in loops.
        
        Raises PauseException if 5 minutes elapsed.
        """
        if self._paused or self._trigger_exists():
            self._handle_pause()

    def _schedule_timer(self):
        """Schedule the background timer."""
        if self._timer:
            self._timer.cancel()
        
        self._timer = threading.Timer(self.interval, self._on_timer_fired)
        self._timer.daemon = True
        self._timer.start()

    def _on_timer_fired(self):
        """Called when timer expires (runs in background thread)."""
        with self._lock:
            if self._paused:
                return  # Already paused
            elapsed = time.time() - (self._start_time or time.time())
            
        # Write trigger file
        self._write_trigger(elapsed)
        
        if self.auto_report:
            self._auto_report(elapsed)

    def _write_trigger(self, elapsed: float):
        """Write trigger file to disk."""
        TRIGGER_FILE.write_text(json.dumps({
            "task": self._task_name,
            "elapsed": elapsed,
            "timestamp": datetime.utcnow().isoformat(),
            "progress": self._progress,
        }))

    def _clear_trigger(self):
        """Remove trigger file."""
        if TRIGGER_FILE.exists():
            TRIGGER_FILE.unlink()
        if REPORT_FILE.exists():
            REPORT_FILE.unlink()

    def _trigger_exists(self) -> bool:
        """Check if trigger file exists."""
        return TRIGGER_FILE.exists()

    def _handle_pause(self):
        """Handle pause — read trigger, generate report, raise exception."""
        with self._lock:
            self._paused = True
            elapsed = time.time() - (self._start_time or time.time())
            
            # Cancel timer
            if self._timer:
                self._timer.cancel()
                self._timer = None
        
        # Load trigger data
        trigger_data = {}
        if TRIGGER_FILE.exists():
            trigger_data = json.loads(TRIGGER_FILE.read_text())
        
        # Generate report
        report = self._generate_report(elapsed, trigger_data)
        
        # Save report to disk
        REPORT_FILE.write_text(json.dumps(report, indent=2))
        
        # Print report to stderr (visible in logs)
        self._print_report(report)
        
        # Clear trigger so next check doesn't re-trigger
        self._clear_trigger()
        
        # Raise exception to stop current work
        raise PauseException(elapsed, self._task_name, self._progress)

    def _auto_report(self, elapsed: float):
        """Auto-generate report when timer fires."""
        report = self._generate_report(elapsed, {})
        REPORT_FILE.write_text(json.dumps(report, indent=2))
        self._print_report(report)
        
        # Write trigger so next check_pause() will raise
        self._write_trigger(elapsed)

    def _generate_report(self, elapsed: float, trigger_data: dict) -> dict:
        """Generate a pause report."""
        # Try to gather system state
        db_count = 0
        try:
            import sqlite3
            from .storage import DB_PATH
            if DB_PATH.exists():
                conn = sqlite3.connect(DB_PATH)
                row = conn.execute("SELECT COUNT(*) FROM land_profiles").fetchone()
                db_count = row[0] if row else 0
                conn.close()
        except Exception:
            pass
        
        report = {
            "event": "PAUSE_TRIGGERED",
            "task": self._task_name,
            "elapsed_seconds": round(elapsed, 1),
            "elapsed_formatted": f"{int(elapsed // 60)}m {int(elapsed % 60)}s",
            "timestamp": datetime.utcnow().isoformat(),
            "progress": self._progress,
            "system_state": {
                "db_profiles": db_count,
            },
            "message": (
                f"⏸️ PAUSE: '{self._task_name}' ran for {int(elapsed // 60)}m {int(elapsed % 60)}s\n"
                f"   Progress: {json.dumps(self._progress)}\n"
                f"   DB profiles: {db_count}\n"
                f"\n   Your call: [CONTINUE] [STOP] [REDIRECT]"
            ),
        }
        return report

    def _print_report(self, report: dict):
        """Print report to stderr."""
        print(report["message"], file=sys.stderr, flush=True)

    def reset(self, new_task_name: str = None, progress: dict = None):
        """Reset timer for next 5-minute chunk.
        
        Call this after user says "continue".
        """
        with self._lock:
            self._clear_trigger()
            self._paused = False
            if new_task_name:
                self._task_name = new_task_name
            if progress is not None:
                self._progress = progress
            self._start_time = time.time()
            self._schedule_timer()
            
        print(f"⏱️  Timer RESET: '{self._task_name}' | Next pause in {self.interval:.0f}s", file=sys.stderr)

    def end_task(self):
        """End current task, cancel timer."""
        with self._lock:
            self._paused = True
            if self._timer:
                self._timer.cancel()
                self._timer = None
            self._clear_trigger()
            elapsed = time.time() - (self._start_time or time.time())
            
        print(f"✅ Task '{self._task_name}' complete. Elapsed: {int(elapsed // 60)}m {int(elapsed % 60)}s", file=sys.stderr)

    def __enter__(self):
        """Context manager entry."""
        self.start_task(self._task_name or "context_task")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.end_task()
        return False  # Don't swallow exceptions


# ── Decorator ──

def enforce(max_minutes: float = 5.0):
    """Decorator that enforces pause protocol on any function.
    
    Usage:
        @enforce(max_minutes=5)
        def scrape_county():
            ...
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            timer = PauseTimer(interval_seconds=max_minutes * 60)
            timer.start_task(func.__name__)
            
            # Monkey-patch the function's module to expose timer
            # so the function can call timer.update_progress()
            kwargs['_pause_timer'] = timer
            
            try:
                result = func(*args, **kwargs)
                timer.end_task()
                return result
            except PauseException as e:
                timer.end_task()
                raise
        return wrapper
    return decorator


# ── Standalone runner ──

def run_standalone(task_name: str, command: list):
    """Run a shell command with pause timer enforcement.
    
    Usage:
        python -m app.pause_timer "ingestion" -- python scripts/nightly_pipeline.py
    """
    import subprocess
    
    timer = PauseTimer()
    timer.start_task(task_name)
    
    # Start subprocess
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    
    # Monitor output and check for pause trigger
    while True:
        # Check if pause triggered
        if timer._trigger_exists():
            print("\n" + "=" * 60)
            print("⏸️  PAUSE TRIGGERED — killing subprocess for report")
            print("=" * 60)
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
            
            # Handle pause
            try:
                timer._handle_pause()
            except PauseException:
                pass
            
            print("\n🔄 Restarting subprocess...")
            timer.reset(task_name)
            process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            continue
        
        # Check if process finished
        ret = process.poll()
        if ret is not None:
            timer.end_task()
            break
        
        time.sleep(1)
    
    return ret


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Run command with pause timer")
    parser.add_argument("task_name", help="Name of the task")
    parser.add_argument("command", nargs=argparse.REMAINDER, help="Command to run")
    args = parser.parse_args()
    
    sys.exit(run_standalone(args.task_name, args.command))
