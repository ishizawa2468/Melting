"""
各種クラスをnotebookと同じ階層でimportしてテスト
"""

import os
import sys
sys.path.append(os.path.abspath('../'))
import init_notebook
# ↑の設定はこの階層のすべてのnotebookに書かないといけない

from Setting import Setting

setting = Setting()

setting.display_setting_files()