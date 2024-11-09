import os
import json
from Setting import Setting
from Storage import Storage

class Run(Setting):
    def __init__(self):
        super().__init__()
        self.path_to_current_run = os.path.join(self.PATH_TO_RUN_PARAMS, "current_run.txt")
        self.path_to_record = os.path.join(self.PATH_TO_RUN_PARAMS, 'record')
        self.storage = Storage()
        ## self.path_to_runs_list = os.path.join(self.path_to_run_params, "run_list.csv")

    def get_run_name(self):
        with open(self.path_to_current_run, 'r') as f:
            run_name = f.read()
        return run_name

    def get_run_hdf5_path(self):
        return os.path.join(self.storage.path_to_run_hdf, self.get_run_name()+".hdf5")

    def get_heavy_hdf_folder_path(self):
        return self.storage.path_to_heavy_hdf

    def create_writer(self):
        self.writer = RunWriter()
        self.writer.cell_name = self.cell_name
        self.writer.run_name = self.run_name
        self.writer.run_path = self.run_path

    def create_controller(self):
        self.controller = RunsController()

    def sync_from_controller(self):
        # controllerの値をRunに同期
        self.sample_name = self.controller.sample_name
        self.cell_name = self.controller.cell_name
        self.run_name = self.controller.run_name
        self.run_path = self.controller.run_path

    def get_file_path(self, target="", excludes=[], log=False) -> str:
        # targetsを含んでexcludesを含まないものを返す
        files = os.listdir(self.run_path)

        for i, file in enumerate(files):
            print(f"{i+1}: {file}") if log else None
            # 隠しファイルはスキップ
            if file.startswith('.'):
                continue
            if target in file:  # targetが含まれるファイル名
                excluded = False
                for ex in excludes:  # excludes のいずれかに該当する場合を弾く
                    if ex in file:
                        print(f"target: {file}, but excluded by {ex}") if log else None
                        excluded = True
                        break  # excludesに該当するものがあれば、そのファイルをスキップ

                if not excluded:
                    print(f"target: {file}") if log else None
                    return file  # 条件を満たしたファイルを返す
            else:
                print(f"{file} is out of target.") if log else None

        # 該当するファイルが無い場合
        return None

    def get_rel_path(self, path=""):
        data_root = self.storage.path_to_data_root
        if data_root not in path:
            raise Exception(f"{path} は {data_root} を含みません。")
        return path.replace(data_root + "/", "")


class RunWriter(Run):
    def __init__(self):
        super().__init__()

    def get_run_name(self, run_path: str) -> str:
        return run_path.split('/')[-2] + "_" + run_path.split('/')[-1]

    def update_current_run(self, run_name: str):
        # 一応変更前を告知する
        with open(self.path_to_current_run, 'r') as f:
            content = f.read()
            print("前に設定されていたrun: " + content)
        # 古いのを消して、新しいものを記入する
        with open(self.path_to_current_run, 'w') as f:
            f.write(run_name)
        # 新しいのを表示
        with open(self.path_to_current_run, 'r') as f:
            content = f.read()
            print("設定されたrun: " + content)

    def save_record(self, record: {}):
        path = os.path.join(self.path_to_record, f"{self.cell_name}_{self.run_name}.json")
        with open(path, 'w') as f:
            json.dump(record, f, ensure_ascii=False)
        print(f"Saved at {path}")

class RunReader(Run):
    def __init__(self, run_name=None):
        super().__init__()
        if run_name is None:
            self._set_run_from_txt()
        else:
            self._set_run_by_arg(run_name)
        self._read_current_record()
        self._set_abs_path()

    """current_run.txtから現在のrunを取得する"""
    def _set_run_from_txt(self):
        with open(self.path_to_current_run, 'r') as f:
            run = f.read()
        self.current_run = run

    def _set_run_by_arg(self, run_name):
        self.current_run = run_name

    """current_runのjsonを読み込む"""
    def _read_current_record(self) -> dict:
        path = os.path.join(self.path_to_record, f"{self.current_run}.json")
        with open(path, 'r') as f:
            record = json.load(f)
        self.record = record

    """recordを更新する"""
    def update_record(self, *, key: str, value):
        path = os.path.join(self.path_to_record, f"{self.current_run}.json")
        with open(path, 'r') as f: # 現在の内容を読み込む
            record = json.load(f)
        record[key] = value # 追加
        with open(path, 'w') as f: # 追加したものを書き込み
            json.dump(record, f, ensure_ascii=False)
            print(f"{path} の {key} に値が追加されました。")

    """外部ストレージからのpathを設定"""
    def _set_abs_path(self):
        self.abs_path = os.path.join(self.storage.path_to_data_root, self.record['rel_path'])


"""
runの設定のコントローラー
"""
class RunsController(Run):
    def __init__(self):
        super().__init__()

    # 対話型で操作する
    def choose_run(self) -> str:
        # 初期化
        sample_path, cell_path, run_path = None, None, None
        # 試料を選択
        while sample_path is None:
            print("\n試料を選択")
            sample_path = self._get_input(self.storage.path_to_data_root) # 選択肢を受け取り、pathを得る
        self.sample_name = sample_path.split('/')[-1] # 名前だけsetする
        # セルを選択
        while cell_path is None:
            print("\nセルを選択")
            cell_path = self._get_input(sample_path)
        self.cell_name = cell_path.split('/')[-1]
        # runを選択
        while run_path is None:
            print("\nrunを選択")
            run_path = self._get_input(cell_path)
        self.run_path = run_path
        self.run_name = run_path.split('/')[-1]
        return run_path

    def _get_input(self, path) -> str:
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
