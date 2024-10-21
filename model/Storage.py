import os
import json
from Setting import Setting

class Storage(Setting):
    def __init__(self):
        super().__init__()
        self.path_to_storage_json = os.path.join(self.PATH_TO_SETTING, "storage_setting.json")
        self._set_storage_path()

    """jsonからstorageへのpathを読み込んで設定する"""
    def _set_storage_path(self):
        with open(self.path_to_storage_json, "r") as f:
            data = json.load(f)
        self.path_to_data_root = data.get("path_to_data_root") # 実験データのrootフォルダ
        self.path_to_run_hdf = data.get("path_to_run_hdf") # それぞれのrunのHDF
        self.path_to_save_fig = data.get("path_to_save_fig")# 図を保存するとこ
        self.path_to_heavy_hdf = data.get("path_to_heavy_hdf")
        # ログを保存するとこ

    """storage_setting.jsonの内容を表示する"""
    def display(self):
        try:
            with open(self.path_to_json, 'r', encoding='utf-8') as f:
                data = json.load(f)
                print(data)
        except FileNotFoundError:
            print(f"ファイルが見つかりません: {self.path_to_json}")
        except json.JSONDecodeError:
            print(f"JSONデコードエラー: {self.path_to_json}")
