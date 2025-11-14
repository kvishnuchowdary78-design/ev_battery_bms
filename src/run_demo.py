# run_demo.py
import os
import sys

def print_header(text):
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70 + "\n")

def run_step(step_name, script_path, optional=False):
    """Run a script and handle errors"""
    print_header(f"STEP: {step_name}")
    
    if optional:
        response = input(f"Run {step_name}? (y/n): ")
        if response.lower() != 'y':
            print("Skipped.")
            return
    
    print(f"Running: python {script_path}\n")
    exit_code = os.system(f"python {script_path}")
    
    if exit_code != 0:
        print(f"\n❌ Error in {step_name}")
        sys.exit(1)
    else:
        print(f"\n✓ {step_name} completed successfully!")

def main():
    print_header("EV BATTERY BMS - COMPLETE DEMO")
    print("This script will run the entire pipeline automatically.")
    print("\nSteps:")
    print("  1. Generate sample data")
    print("  2. Preprocess data")
    print("  3. Train LSTM model")
    print("  4. Test LSTM model")
    print("  5. Train RL agent")
    print("  6. Evaluate system")
    print("  7. Run dashboard (optional)")
    
    input("\nPress Enter to start...")
    
    # Step 1: Generate data
    run_step("Generate Sample Data", "src/generate_sample_data.py")
    
    # Step 2: Preprocess
    run_step("Data Preprocessing", "src/preprocess_data.py")
    
    # Step 3: Train LSTM
    run_step("Train LSTM Model", "src/train_lstm.py")
    
    # Step 4: Test LSTM
    run_step("Test LSTM Model", "src/test_model.py")
    
    # Step 5: Train RL
    run_step("Train RL Agent", "src/train_rl.py")
    
    # Step 6: Evaluate
    run_step("Evaluate System", "src/evaluate_system.py")
    
    # Step 7: Dashboard (optional)
    run_step("Run Live Dashboard", "src/dashboard.py", optional=True)
    
    print_header("🎉 ALL STEPS COMPLETED SUCCESSFULLY! 🎉")
    print("\nGenerated files:")
    print("  📁 data/processed/     - Preprocessed datasets")
    print("  🤖 models/             - Trained models")
    print("  📊 results/            - Plots and metrics")
    print("  📝 logs/               - Training logs")
    print("\nNext steps:")
    print("  - View results in results/ folder")
    print("  - Check TensorBoard: tensorboard --logdir=logs/sac/")
    print("  - Modify hyperparameters and retrain")
    print("  - Deploy to real hardware")

if __name__ == "__main__":
    main()