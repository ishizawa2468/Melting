"""
設定に関するjsonやcsv, pathなどを処理するクラス

"""

import os

class Setting:
    def __init__(self):
        self.path_to_setting = "../../setting"

    def test(self):
        print(os.listdir(self.path_to_setting))