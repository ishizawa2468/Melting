
import os
import json
import pandas as pd
from Setting import Setting


"""
runの設定のコントローラー
"""
class RunsController(Setting):
    def __init__(self):
        super.__init__()
        self.path_to_runs_list = os.path.join(self.path_to_runs, "run_list.csv")
        self.run_df = pd.read_csv(self.path_to_run_list)
        self.path_to_current_run = os.path.join(self.path_to_runs, "current_run.txt")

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


class StorageEditor(Setting):
    def __init__(self):
        super().__init__()
        self.path_to_json = os.path.join(self.path_to_setting, "storage_setting.json")

    """storage_setting.jsonの内容を表示する"""
    def display_current_setting(self):
        try:
            with open(self.path_to_json, 'r', encoding='utf-8') as f:
                data = json.load(f)
                print(json.dumps(data, indent=4, ensure_ascii=False))
        except FileNotFoundError:
            print(f"ファイルが見つかりません: {self.path_to_json}")
        except json.JSONDecodeError:
            print(f"JSONデコードエラー: {self.path_to_json}")
