#!/usr/bin/env python3
"""
Build script for Tent of Trials.
Generates build diagnostics including full logd file on all platforms.
"""

import os
import sys
import platform
import subprocess
import zipfile
import json
import datetime
import traceback
from pathlib import Path

# Project root directory
PROJECT_ROOT = Path(__file__).parent.absolute()
LOG_DIR = PROJECT_ROOT / "logs"
DIAGNOSTICS_DIR = PROJECT_ROOT / "diagnostics"

def ensure_directories():
    """Create necessary directories if they don't exist."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    DIAGNOSTICS_DIR.mkdir(parents=True, exist_ok=True)

def get_system_info():
    """Collect system information for diagnostics."""
    return {
        "os": platform.system(),
        "os_version": platform.version(),
        "os_release": platform.release(),
        "architecture": platform.machine(),
        "processor": platform.processor(),
        "python_version": sys.version,
        "python_executable": sys.executable,
        "platform_details": platform.platform(),
        "environment_variables": dict(os.environ),
        "current_working_directory": str(Path.cwd()),
        "project_root": str(PROJECT_ROOT),
    }

def get_build_config():
    """Get build configuration details."""
    config = {
        "build_time": datetime.datetime.now().isoformat(),
        "build_host": platform.node(),
        "user": os.environ.get("USERNAME", os.environ.get("USER", "unknown")),
    }
    return config

def collect_log_files():
    """Collect all log files from the log directory."""
    log_files = {}
    if LOG_DIR.exists():
        for log_file in LOG_DIR.iterdir():
            if log_file.is_file():
                try:
                    with open(log_file, "r", encoding="utf-8", errors="replace") as f:
                        log_files[log_file.name] = f.read()
                except Exception as e:
                    log_files[log_file.name] = f"Error reading log file: {e}"
    return log_files

def generate_diagnostics(build_success=True, error_info=None):
    """
    Generate comprehensive build diagnostics archive.
    
    Args:
        build_success: Whether the build was successful
        error_info: Error information if build failed
    """
    ensure_directories()
    
    # Create timestamp for unique filename
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    diagnostics_file = DIAGNOSTICS_DIR / f"build_diagnostics_{timestamp}.zip"
    
    diagnostics_data = {
        "build_success": build_success,
        "timestamp": timestamp,
        "system_info": get_system_info(),
        "build_config": get_build_config(),
        "error_info": error_info or {},
        "log_files": collect_log_files(),
    }
    
    # Create zip archive with diagnostics
    with zipfile.ZipFile(diagnostics_file, "w", zipfile.ZIP_DEFLATED) as zf:
        # Add JSON diagnostics data
        zf.writestr("diagnostics.json", json.dumps(diagnostics_data, indent=2, default=str))
        
        # Add individual log files
        for log_name, log_content in diagnostics_data["log_files"].items():
            zf.writestr(f"logs/{log_name}", log_content)
        
        # Add system info as separate file
        zf.writestr("system_info.json", json.dumps(diagnostics_data["system_info"], indent=2, default=str))
        
        # Add build config
        zf.writestr("build_config.json", json.dumps(diagnostics_data["build_config"], indent=2, default=str))
        
        # Add error info if build failed
        if error_info:
            zf.writestr("error_info.json", json.dumps(error_info, indent=2, default=str))
    
    print(f"Diagnostics generated: {diagnostics_file}")
    return diagnostics_file

def run_build():
    """Execute the actual build process."""
    print("Starting build process...")
    
    # Example build steps - replace with actual build commands
    build_commands = [
        ["echo", "Build step 1: Configuration"],
        ["echo", "Build step 2: Compilation"],
        ["echo", "Build step 3: Testing"],
    ]
    
    for cmd in build_commands:
        print(f"Running: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
        print(result.stdout)
        if result.stderr:
            print(f"STDERR: {result.stderr}", file=sys.stderr)
        if result.returncode != 0:
            raise subprocess.CalledProcessError(result.returncode, cmd)
    
    print("Build completed successfully.")
    return True

def main():
    """Main build entry point."""
    print(f"Tent of Trials Build Script")
    print(f"Platform: {platform.system()} {platform.release()}")
    print(f"Python: {sys.version}")
    print("=" * 50)
    
    ensure_directories()
    
    build_success = False
    error_info = None
    
    try:
        # Run the actual build
        build_success = run_build()
    except Exception as e:
        build_success = False
        error_info = {
            "error_type": type(e).__name__,
            "error_message": str(e),
            "traceback": traceback.format_exc(),
        }
        print(f"Build failed: {e}", file=sys.stderr)
        traceback.print_exc()
    finally:
        # Always generate diagnostics, even on failure
        print("\nGenerating build diagnostics...")
        diagnostics_file = generate_diagnostics(
            build_success=build_success,
            error_info=error_info
        )
        
        # Ensure diagnostics are uploaded/available even on failure
        if diagnostics_file.exists():
            print(f"Diagnostics file size: {diagnostics_file.stat().st_size} bytes")
            print(f"Diagnostics available at: {diagnostics_file}")
    
    # Return appropriate exit code
    return 0 if build_success else 1

if __name__ == "__main__":
    sys.exit(main())