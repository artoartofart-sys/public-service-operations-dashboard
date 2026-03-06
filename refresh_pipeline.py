import subprocess
import sys

def run_step(step_name, command):
    print(f"\n--- Running: {step_name} ---")
    result = subprocess.run(command, shell=True)
    if result.returncode != 0:
        print(f"Step failed: {step_name}")
        sys.exit(1)
    print(f"Completed: {step_name}")

def main():
    run_step("Generate synthetic operations data", "python generate_data.py")
    run_step("Validate raw data", "python validate_data.py")
    run_step("Load data into SQLite database", "python load_to_db.py")
    print("\nPipeline refresh completed successfully.")

if __name__ == "__main__":
    main()