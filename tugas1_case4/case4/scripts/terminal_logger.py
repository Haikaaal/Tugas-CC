#!/usr/bin/env python3

import os
import sys
import time
import threading
import signal
from datetime import datetime
from pathlib import Path
import subprocess

class TerminalLogger:
    def __init__(self, log_dir="/logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        self.session_number = 1
        self.current_log_file = None
        self.last_input_time = time.time()
        self.timeout_seconds = 60
        self.logging_active = False
        
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
        
    def signal_handler(self, signum, frame):
        print("\n\n[Logger] Stopping terminal logger...")
        self.stop_logging()
        sys.exit(0)
        
    def create_new_session(self):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"terminal_session_{self.session_number}_{timestamp}.txt"
        self.current_log_file = self.log_dir / filename
        self.session_number += 1

        with open(self.current_log_file, 'w') as f:
            f.write(f"=== Terminal Logging Session Started ===\n")
            f.write(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Session Number: {self.session_number - 1}\n")
            f.write(f"Format: [timestamp] $ command\n")
            f.write(f"        output (indented)\n")
            f.write("=" * 50 + "\n\n")
            
        print(f"\n[Logger] New session started: {filename}")
        
    def log_command(self, command, output=None):
        if not self.current_log_file:
            return
            
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] $ {command}\n"
        
        if output is not None and output.strip():
            indented_output = '\n'.join(f"    {line}" for line in output.split('\n') if line.strip())
            log_entry += f"{indented_output}\n"
        
        log_entry += "\n"
        
        try:
            with open(self.current_log_file, 'a') as f:
                f.write(log_entry)
        except Exception as e:
            print(f"[Logger] Error writing to log: {e}")
            
    def end_session(self, reason="timeout"):
        if not self.current_log_file:
            return
            
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        try:
            with open(self.current_log_file, 'a') as f:
                f.write(f"\n=== Session Ended ===\n")
                f.write(f"End Time: {timestamp}\n")
                f.write(f"Reason: {reason}\n")
                f.write("=" * 50 + "\n")
        except Exception as e:
            print(f"[Logger] Error ending session: {e}")
            
        print(f"\n[Logger] Session ended ({reason}): {self.current_log_file.name}")
        self.current_log_file = None
        self.logging_active = False
        
    def timeout_monitor(self):
        while True:
            time.sleep(1)
            if self.logging_active and time.time() - self.last_input_time > self.timeout_seconds:
                self.end_session("timeout - 1 minute inactive")
                break

    def execute_command(self, command):
        try:
            cmd = command.strip()

            if cmd == "clear":
                os.system('clear')
                return ""
            
            if cmd.startswith('cd '):
                try:
                    new_dir = cmd[3:].strip()
                    if not new_dir:
                        new_dir = '/logs'
                    os.chdir(new_dir)
                    return f"Changed directory to: {os.getcwd()}"
                except Exception as e:
                    return f"cd: {e}"
            
            try:
                cmd_parts = cmd.split()
                if not cmd_parts:
                    return ""

                result = subprocess.run(
                    cmd_parts,
                    capture_output=True,
                    text=True,
                    timeout=10,
                    cwd=os.getcwd()
                )
                
                if result.returncode == 0:
                    return result.stdout.strip() if result.stdout else "Command executed successfully"
                else:
                    error_msg = result.stderr.strip() if result.stderr else f"Command failed with exit code {result.returncode}"
                    return f"Error: {error_msg}"
                    
            except subprocess.TimeoutExpired:
                return "Error: Command timed out (10 seconds)"
            except FileNotFoundError:
                return f"Error: Command '{cmd_parts[0]}' not found"
            except Exception as e:
                return f"Error executing command: {e}"
                
        except Exception as e:
            return f"Error: {e}"

    def run_interactive_mode(self):
        print("=== Terminal Logger - Case 4 ===")
        print("Type commands and press Enter. Logger will:")
        print("- Start new session on first command")
        print("- Log both commands AND their outputs")
        print("- Stop after 1 minute of inactivity") 
        print("- Stop when you type 'clear'")
        print("- Start new session when you type again after stopping")
        print("- Execute real Linux commands!")
        print("Press Ctrl+C to exit completely")
        print("-" * 50)
        
        username = os.getenv('USER') or os.getenv('USERNAME') or 'ubuntu'
        hostname = "container"
        
        try:
            while True:
                current_dir = os.getcwd()
                short_dir = os.path.basename(current_dir) or current_dir
                prompt = f"{username}@{hostname}:{short_dir}$ "
                
                try:
                    command = input(prompt)
                    self.last_input_time = time.time()
                    
                    if not self.logging_active:
                        self.create_new_session()
                        self.logging_active = True
                        timeout_thread = threading.Thread(target=self.timeout_monitor, daemon=True)
                        timeout_thread.start()
                    
                    if command.strip():
                        if command.strip() == "clear":
                            self.log_command(command.strip())
                            self.end_session("clear command")
                            os.system('clear')
                            print("=== Terminal Logger - Case 4 ===")
                            print("Session ended due to 'clear' command.")
                            print("Type any command to start a new session.")
                            print("-" * 50)
                        else:
                            output = self.execute_command(command.strip())
                            
                            self.log_command(command.strip(), output)
                            
                            if output:
                                print(output)
                    
                except (EOFError, KeyboardInterrupt):
                    break
                    
        except KeyboardInterrupt:
            pass
        finally:
            if self.logging_active:
                self.end_session("logger shutdown")
                
    def stop_logging(self):
        if self.logging_active:
            self.end_session("manual stop")

def main():
    logger = TerminalLogger()
    
    try:
        if os.path.exists('/.dockerenv'):
            print("[Logger] Running in Docker container")
            
        logger.run_interactive_mode()
        
    except Exception as e:
        print(f"[Logger] Error: {e}")
        logger.stop_logging()
        sys.exit(1)

if __name__ == "__main__":
    main()
