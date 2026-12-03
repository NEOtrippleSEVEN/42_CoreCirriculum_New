# import sys
# from pathlib import Path

# root_dir = sys.path.append(str(Path(__file__).resolve().parent.parent))
# if str(root_dir) is not sys.path:
# 	sys.path.insert(0, root_dir)

import alchemy

print("=== Transmutation 0 ===")
print("using file alchemy/transmutation/recipes.py directly")
print(f"Testing lead to gold: {alchemy.lead_to_gold()}\n")
