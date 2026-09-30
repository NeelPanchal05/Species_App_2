import asyncio
from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, RichLog
from textual.containers import Horizontal
import sys
import os

class RunnerApp(App):
    """A Textual App to run and view frontend and backend logs side-by-side."""

    # Set some basic CSS for layout and styling
    CSS = """
    RichLog {
        border: solid green;
        height: 100%;
        width: 1fr;
    }
    #backend-log {
        border: solid cyan;
    }
    """
    
    # Define interactive keybinds
    BINDINGS = [
        ("q", "quit", "Quit servers and exit"),
        ("f", "focus_frontend", "Focus Frontend"),
        ("b", "focus_backend", "Focus Backend"),
        ("c", "clear_logs", "Clear Logs"),
    ]

    def __init__(self):
        super().__init__()
        self.backend_proc = None
        self.frontend_proc = None

    def compose(self) -> ComposeResult:
        """Create child widgets for the app."""
        yield Header()
        with Horizontal():
            # Create two RichLog widgets for side-by-side logs
            self.frontend_log = RichLog(id="frontend-log", name="Frontend", highlight=True)
            self.backend_log = RichLog(id="backend-log", name="Backend", highlight=True)
            yield self.frontend_log
            yield self.backend_log
        yield Footer()

    async def on_mount(self) -> None:
        """Called when app starts. Launch subprocesses here."""
        self.frontend_log.write("Starting Frontend Server (Port 3000)...")
        self.frontend_log.border_title = "Frontend (HTTP Server)"
        
        self.backend_log.write("Starting Backend Server (Port 8000)...")
        self.backend_log.border_title = "Backend (Uvicorn)"
        
        env = os.environ.copy()
        # Ensure outputs are not overly buffered
        env["PYTHONUNBUFFERED"] = "1"
        
        python_exe = sys.executable or "python"
        
        try:
            # Launch Backend Server
            self.backend_proc = await asyncio.create_subprocess_exec(
                python_exe, "-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", "8000",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.STDOUT,
                cwd="backend",
                env=env
            )
            
            # Launch Frontend Server
            self.frontend_proc = await asyncio.create_subprocess_exec(
                python_exe, "-m", "http.server", "3000", "--bind", "127.0.0.1",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.STDOUT,
                cwd="frontend",
                env=env
            )

            # Start reading logs asynchronously
            asyncio.create_task(self.read_stream(self.backend_proc.stdout, self.backend_log))
            asyncio.create_task(self.read_stream(self.frontend_proc.stdout, self.frontend_log))
            
        except Exception as e:
            self.frontend_log.write(f"Error starting processes: {e}")
            self.backend_log.write(f"Error starting processes: {e}")

    async def read_stream(self, stream, log_widget):
        """Read lines from stream and write to the corresponding widget."""
        while True:
            try:
                line = await stream.readline()
                if not line:
                    break
                # Decode and strip newline characters
                text = line.decode('utf-8', errors='replace').rstrip('\r\n')
                log_widget.write(text)
            except Exception as e:
                log_widget.write(f"Stream read error: {e}")
                break

    # Actions bound to key presses
    def action_focus_frontend(self) -> None:
        """Focus the frontend log so scrolling applies to it."""
        self.frontend_log.focus()

    def action_focus_backend(self) -> None:
        """Focus the backend log so scrolling applies to it."""
        self.backend_log.focus()
        
    def action_clear_logs(self) -> None:
        """Clear the content of the focused log widget (or both)."""
        self.frontend_log.clear()
        self.backend_log.clear()

    async def action_quit(self) -> None:
        """Cleanly terminate servers on quit."""
        self.frontend_log.write("Shutting down frontend server...")
        self.backend_log.write("Shutting down backend server...")
        
        if self.backend_proc and self.backend_proc.returncode is None:
            self.backend_proc.terminate()
        if self.frontend_proc and self.frontend_proc.returncode is None:
            self.frontend_proc.terminate()
            
        # Give them a moment to terminate cleanly
        await asyncio.sleep(0.5)
        self.exit()

if __name__ == "__main__":
    app = RunnerApp()
    app.run()
