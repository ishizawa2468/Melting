"""
設定に関するjsonやcsv, pathなどを処理するクラス

"""

from Common import Common
import os

class Setting(Common):
    def __init__(self):
        super().__init__()
        self.path_to_setting = "../../setting"

