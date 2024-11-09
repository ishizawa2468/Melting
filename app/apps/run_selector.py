import streamlit as st
import os
import json

# グローバル変数の定義
PATH_TO_RUN_PARAMS = "params/runs"
PATH_TO_STORAGE_JSON = "params/setting/storage_setting.json"
PATH_TO_RECORD = os.path.join(PATH_TO_RUN_PARAMS, 'record')
PATH_TO_CURRENT_RUN = os.path.join(PATH_TO_RUN_PARAMS, "current_run.txt")


# Storage クラス
class Storage:
    def __init__(self):
        self.path_to_storage_json = PATH_TO_STORAGE_JSON
        self._set_storage_path()

    def _set_storage_path(self):
        """JSONファイルからパス情報を取得"""
        with open(self.path_to_storage_json, "r") as f:
            data = json.load(f)
        self.path_to_data_root = data.get("path_to_data_root")  # 実験データのrootフォルダ
        self.path_to_run_hdf = data.get("path_to_run_hdf")  # RunのHDFファイルのパス
        self.path_to_save_fig = data.get("path_to_save_fig")  # 図を保存するフォルダ
        self.path_to_heavy_hdf = data.get("path_to_heavy_hdf")  # 大容量HDFファイルのパス


# RunWriter クラス
class RunWriter:
    def __init__(self):
        self.path_to_record = PATH_TO_RECORD
        self.path_to_current_run = PATH_TO_CURRENT_RUN
        os.makedirs(self.path_to_record, exist_ok=True)

    def get_file_path(self, base_path: str, target: str, log: bool = True, excludes: list = []):
        """特定のファイルパスを取得（隠しファイルを除外）"""
        try:
            files = [
                f for f in os.listdir(base_path)
                if not f.startswith('.') and target in f and all(ex not in f for ex in excludes)
            ]
            if files:
                full_path = os.path.join(base_path, files[0])
                if log:
                    print(f"Found {target}: {full_path}")
                return full_path
            else:
                if log:
                    print(f"{target} not found in {base_path}")
                return None
        except FileNotFoundError:
            if log:
                print(f"Directory not found: {base_path}")
            return None

    def save_record(self, record: dict):
        """Run情報をJSONに保存"""
        path = os.path.join(self.path_to_record, f"{record['cell_name']}_{record['run_name']}.json")
        with open(path, 'w') as f:
            json.dump(record, f, ensure_ascii=False, indent=4)
        print(f"Run情報が {path} に保存されました")
        st.success(f"Run情報が {path} に保存されました！")

    def update_current_run(self, run_name: str):
        """current_run.txtにRun名を保存"""
        with open(self.path_to_current_run, "w") as f:
            f.write(run_name)
        print(f"Current run updated to: {run_name}")
        st.success(f"Current Run: {run_name} に設定されました！")

    def get_current_run(self):
        """current_run.txtの内容を取得"""
        if os.path.exists(self.path_to_current_run):
            with open(self.path_to_current_run, "r") as f:
                return f.read().strip()
        return None


# ユーティリティ関数
def get_folders(path, exclusions=["__pycache__", ".DS_Store", ".pyc", "_"]):
    """ディレクトリ内のフォルダを取得"""
    try:
        folders = sorted([
            item for item in os.listdir(path)
            if os.path.isdir(os.path.join(path, item)) and not any(ex in item for ex in exclusions)
        ])
        return folders
    except FileNotFoundError:
        st.error(f"ディレクトリが見つかりません: {path}")
        return []


# Streamlit アプリ
st.title("Run Selector")

# カスタムCSSを使用して全体の幅を広げる
st.markdown(
    """
    <style>
    .block-container {
        width: 90% !important;           /* 画面幅の90%に設定 */
        max-width: 2000px !important;     /* 最大幅を2000pxに制限 */
        padding-left: 5%;
        padding-right: 5%;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# カラムの設定
left_col, right_col = st.columns(2)

# StorageとRunWriterの初期化
storage = Storage()
writer = RunWriter()

# 左カラム：試料選択〜ファイルプレビュー
with left_col:
    # Step 1: 試料の選択
    st.header("1. 試料を選択")
    sample_folders = get_folders(storage.path_to_data_root)
    sample_name = st.selectbox("試料を選択", sample_folders)

    # Step 2: セルの選択
    st.header("2. セルを選択")
    if sample_name:
        cell_path = os.path.join(storage.path_to_data_root, sample_name)
        cell_folders = get_folders(cell_path)
        cell_name = st.selectbox("セルを選択", cell_folders)
    else:
        cell_name = None

    # Step 3: Run番号の選択とファイルプレビュー
    st.header("3. Run番号を選択")
    if cell_name:
        run_path = os.path.join(cell_path, cell_name)
        run_folders = get_folders(run_path)
        run_name = st.selectbox("Runを選択", run_folders)
    else:
        run_name = None

    # ファイルプレビュー
    if run_name:
        st.write(f"選択された Run: {sample_name} > {cell_name} > {run_name}")
        run_base_path = os.path.join(run_path, run_name)

        # ファイル存在確認と名前の取得
        nxs_file = writer.get_file_path(run_base_path, target=".nxs", log=False)
        spe_file = writer.get_file_path(run_base_path, target=".spe", log=False)
        dist_file = writer.get_file_path(run_base_path, target="dist", log=False)
        calib_file = writer.get_file_path(run_base_path, target="calib", excludes=["poni"], log=False)

        # ファイル情報を表示
        st.subheader("ファイルプレビュー")
        st.write("ファイル確認結果：")
        st.write(f"- `.nxs` ファイル: {'✔️ ' + os.path.basename(nxs_file) if nxs_file else '❌'}")
        st.write(f"- `.spe` ファイル: {'✔️ ' + os.path.basename(spe_file) if spe_file else '❌'}")
        st.write(f"- `dist` ファイル: {'✔️ ' + os.path.basename(dist_file) if dist_file else '❌'}")
        st.write(f"- `calib` ファイル: {'✔️ ' + os.path.basename(calib_file) if calib_file else '❌'}")

# 右カラム：record確認と保存ボタン
with right_col:
    if run_name:
        # 現在の current_run.txt の内容を表示
        st.subheader("現在の Current Run")
        current_run = writer.get_current_run()
        if current_run:
            st.write(f"現在の Run: {current_run}")
        else:
            st.write("current_run.txt が設定されていません。")

        # 既存の record.json の内容を表示
        record_file_path = os.path.join(PATH_TO_RECORD, f"{cell_name}_{run_name}.json")
        if os.path.exists(record_file_path):
            st.subheader("既存のRecord情報")
            with open(record_file_path, "r") as f:
                record_data = json.load(f)
            st.json(record_data)
        else:
            st.subheader("Record情報")
            st.write("既存のRecord情報はありません。")

        # 確認チェックボックス
        st.subheader("JSON上書き確認")
        confirm_overwrite = st.checkbox("既存のJSONファイルを上書き保存する")

        # 保存ボタン
        if st.button("JSONとcurrent_run.txtの両方を保存"):
            if confirm_overwrite or not os.path.exists(record_file_path):
                # Run情報の作成
                record = {
                    "sample_name": sample_name,
                    "cell_name": cell_name,
                    "run_name": run_name,
                    "rel_path": f"{sample_name}/{cell_name}/{run_name}",
                    "nxs_name": os.path.basename(nxs_file) if nxs_file else None,
                    "spe_name": os.path.basename(spe_file) if spe_file else None,
                    "dist_name": os.path.basename(dist_file) if dist_file else None,
                    "calib_name": os.path.basename(calib_file) if calib_file else None,
                }
                # 保存
                writer.save_record(record)
                writer.update_current_run(f"{cell_name}_{run_name}")
            else:
                st.warning("JSON上書きの確認チェックボックスにチェックを入れてください。")

        if st.button("current_run.txtだけ更新"):
            writer.update_current_run(f"{cell_name}_{run_name}")
