import os
import sys

# notebookのディレクトリを基準にしてパスを追加する
notebook_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
model_path = os.path.abspath(os.path.join(notebook_dir, 'model'))

# modelディレクトリをシステムパスに追加
if model_path not in sys.path:
    sys.path.append(model_path)

print(f"Model path {model_path} is added to sys.path")
