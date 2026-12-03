from pathlib import Path
import sys
sys.argv

full_path = sys.argv[0]

target_file_name = Path(sys.argv[1]).name

print("File name:", target_file_name)
