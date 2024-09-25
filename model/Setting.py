"""
設定に関するjsonやcsv, pathなどを処理するクラス
"""

from Common import Common
import os
import json
import pandas as pd
from termcolor import colored


class Setting(Common):
    """
    各種settingオブジェクトの操作口
    """
    def __init__(self):
        super().__init__()
        self.path_to_setting = "../../setting"
        self.path_to_ref_data = "../../ref_data"
        self.path_to_run_params = "../../run_params"

    def display_setting_files(self):
        """
        settingディレクトリとref_dataディレクトリ内のファイルを階層構造で表示するメソッド。
        """
        print("\n-- 設定ファイル表示 --")
        print("settingディレクトリ内のファイル:")
        self._display_files_recursively(self.path_to_setting)

        print("\nrun_paramsフォルダ内のファイル:")
        self._display_files_recursively(self.path_to_run_params)

        print("\nref_dataディレクトリ内のファイル:")
        self._display_files_recursively(self.path_to_ref_data)

    def _display_files_recursively(self, directory, level=0):
        """
        指定されたディレクトリ内のファイルを階層構造で表示するメソッド。
        """
        for item in os.listdir(directory):
            if item == "Tcalib":
                # T_calibはskip
                continue

            item_path = os.path.join(directory, item)
            if os.path.isdir(item_path):
                if not is_ignore(item):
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
                if not is_ignore(item):
                    print(f"{'|  ' * level}└── {colored('  ' + item, 'light_grey')}")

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


class _Run(Setting):
    def __init__(self):
        super.__init__()
        self.path_to_run_list = os.path.join(self.path_to_ref_data, "run_list.csv")
        self.run_df = pd.read_csv(self.path_to_run_list)

    def get_run_list(self) -> pd.DataFrame:
        return self.run_df

    def display_run_list(self):
        print(self.run_df)


    def choose_run(self, *, query):
        if isinstance(query, int):
            # queryがint型の場合、dataframeのidで検索
            if 'id' in self.run_df.columns:
                result = self.run_df[self.run_df['id'] == query]
            else:
                raise ValueError("idカラムがDataFrameに存在しません。")
        elif isinstance(query, str):
            # queryがstr型の場合、run_nameで検索
            result = self.run_df[self.run_df['run_name'] == query]
        else:
            raise ValueError("クエリはint（id）またはstr（run_name）で指定してください。")

        # 結果が見つからない場合の処理
        if result.empty:
            print("該当するランが見つかりませんでした。")
        else:
            return result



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
