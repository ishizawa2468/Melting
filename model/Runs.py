import os
import json
import pandas as pd
from Setting import Setting
from Storage import Storage

"""
runの設定のコントローラー
"""
class RunsController(Setting):
    def __init__(self):
        super().__init__()
        # runsへのpath設定とリスト読み込み
        self.path_to_runs_list = os.path.join(self.path_to_run_params, "run_list.csv")
        self.path_to_current_run = os.path.join(self.path_to_run_params, "current_run.txt")
        self.run_df = pd.read_csv(self.path_to_runs_list)
        # データストレージへのpath

    # 対話型で操作する
    def choose_run(self) -> str:
        storage = Storage() # pathを使いたいのでオブジェクト化
        # 初期化
        sample_path, cell_path, run_path = None, None, None
        # 試料を選択
        while sample_path is None:
            print("試料を選択")
            sample_path = self._talk_with_user(storage.path_to_data_root)
        # セルを選択
        while cell_path is None:
            print("セルを選択")
            cell_path = self._talk_with_user(sample_path)
        # runを選択
        while run_path is None:
            print("runを選択")
            run_path = self._talk_with_user(cell_path)
        return run_path

    def _talk_with_user(self, path) -> str:
        folders: list = self._search_folder(path)
        folders = self._exclude_specific_files(items=folders,
                                               exclusions=['_', '.'])
        # 辞書にしておく
        items = {}
        for i, folder in enumerate(folders):
            items[i+1] = folder
        # 表示
        self._display_folders(folders)
        # 入力受付とエラー処理
        try:
            choice: int = int(input("選択(整数で入力) > "))
        except ValueError:
            print("Error: 選択肢の整数を入力してください。")
            return None
        if choice not in items.keys():
            print("Error: 選択肢の整数を入力してください。")
            return None
        # 受付完了
        print(f"{choice}: {items[choice]}が選択されました。")
        new_path = os.path.join(path, items[choice])
        return new_path

    def _search_folder(self, path: str) -> list:
        folders = os.listdir(path)
        folders.sort()
        return folders

    def _exclude_specific_files(self, items: list, exclusions: list) -> list:
        folders = [] # returnするリスト
        for item in items: # ファイルごとに
            should_exclude = False
            for target in exclusions: # 除外するものごとに
                if target in item:
                    should_exclude = True
                else:
                    continue
            # print(f"{item = } | {should_exclude = }") # debug用
            if not should_exclude:
                folders.append(item)
        return folders

    def _display_folders(self, target_list: list):
        for i, item in enumerate(target_list):
            print(f"  {i+1: >2}: {item}")
