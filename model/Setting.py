
from Common import Common
import os
from termcolor import colored

"""
設定に関するjsonやcsv, pathなどを処理するクラス
Editorはstreamlitアプリとして実装している
"""
class Setting(Common):
    """
    各種settingオブジェクトの操作口
    """
    def __init__(self):
        super().__init__()
        self.path_to_setting = "../../params/setting"
        self.path_to_ref_data = "../../params/ref_data"
        self.path_to_run_params = "../../params/runs"

class SettingViewer(Setting):
    def __init__(self):
        super().__init__()

    def display_setting_files(self, lists=["setting", "runs", "ref_data"]): # 表示するかどうかを選択できるようlistにしている
        """
        settingディレクトリとref_dataディレクトリ内のファイルを階層構造で表示するメソッド。
        """
        print("\n-- 設定ファイル表示 --")
        if "setting" in lists:
            print("settingディレクトリ内のファイル:")
            self._display_files_recursively(self.path_to_setting)
        if "runs" in lists:
            print("\nrunsフォルダ内のファイル:")
            self._display_files_recursively(self.path_to_run_params)
        if "ref_data" in lists:
            print("\nref_dataディレクトリ内のファイル:")
            self._display_files_recursively(self.path_to_ref_data)

    def _display_files_recursively(self, directory, level=0):
        """
        指定されたディレクトリ内のファイルを階層構造で表示するメソッド。
        """
        for item in os.listdir(directory):
            if item == "T_calib":
                # T_calibはskip
                continue

            item_path = os.path.join(directory, item)
            if os.path.isdir(item_path):
                if not self.ignore(item):
                    print(f"{'|  ' * level}├── {colored('🗄 ' + item + '/', 'black')}")  # ディレクトリの場合
                self._display_files_recursively(item_path, level + 1)
            elif item.endswith('.json'):
                # JSONファイルには特定のアイコンと色をつける
                print(f"{'|  ' * level}└── {colored('📘 ' + item, 'magenta')}")
            elif item.endswith('.csv'):
                # CSVファイルには特定のアイコンと色をつける
                print(f"{'|  ' * level}└── {colored('📊 ' + item, 'green')}")
            else:
                # その他のファイルは通常のアイコンと色をつける
                if not self.ignore(item):
                    print(f"{'|  ' * level}└── {colored('  ' + item, 'light_grey')}")

    def ignore(self, item):
        if item == "__pycache__":
            return True
        elif item.endswith(".pyc"):
            return True
        elif item == ".DS_Store":
            return True
        else:
            return False
