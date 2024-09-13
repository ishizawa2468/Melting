"""
設定に関するjsonやcsv, pathなどを処理するクラス

"""

from Common import Common
import os
import json
from termcolor import colored


class Setting(Common):
    def __init__(self):
        super().__init__()
        self.path_to_setting = "../../setting"
        self.path_to_ref_data = "../../ref_data"


    def display_files_recursively(self, directory, level=0):
        """
        指定されたディレクトリ内のファイルを階層構造で表示するメソッド。
        """
        for item in os.listdir(directory):
            item_path = os.path.join(directory, item)
            if os.path.isdir(item_path):
                if not is_ignore(item):
                    print(f"{'|  ' * level}├── {colored('🗄 ' + item + '/', 'black')}")  # ディレクトリの場合
                self.display_files_recursively(item_path, level + 1)
            elif item.endswith('.json'):
                # JSONファイルには特定のアイコンと色をつける
                print(f"{'|  ' * level}└── {colored('📘 ' + item, 'magenta')}")
            elif item.endswith('.csv'):
                # CSVファイルには特定のアイコンと色をつける
                print(f"{'|  ' * level}└── {colored('📊 ' + item, 'green')}")
            else:
                # その他のファイルは通常のアイコンと色をつける
                if not is_ignore(item):
                    print(f"{'|  ' * level}└── {colored('  ' + item, 'gray')}")

    def display_setting_files(self):
        """
        settingディレクトリとref_dataディレクトリ内のファイルを階層構造で表示するメソッド。
        """
        print("\n-- 設定ファイル表示 --")
        print("settingディレクトリ内のファイル:")
        self.display_files_recursively(self.path_to_setting)

        print("\nref_dataディレクトリ内のファイル:")
        self.display_files_recursively(self.path_to_ref_data)

    def show_storage_setting(self):
        print("\n-- ファイルの参照・保存先一覧 --")
        storage_editor = _StorageEditor()
        storage_editor.display_current_setting()


def is_ignore(item):
    if item == "__pycache__":
        return True
    elif item.endswith(".pyc"):
        return True
    elif item == ".DS_Store":
        return True
    else:
        return False

class _StorageEditor(Setting):
    def __init__(self):
        super().__init__()
        self.path_to_json = os.path.join(self.path_to_setting, "storage_setting.json")

    def display_current_setting(self):
        """
        storage_setting.jsonの内容を表示する
        """
        try:
            with open(self.path_to_json, 'r', encoding='utf-8') as f:
                data = json.load(f)
                print(json.dumps(data, indent=4, ensure_ascii=False))
        except FileNotFoundError:
            print(f"ファイルが見つかりません: {self.path_to_json}")
        except json.JSONDecodeError:
            print(f"JSONデコードエラー: {self.path_to_json}")


# 使用例
# setting = Setting()
# setting.display_setting_files()
