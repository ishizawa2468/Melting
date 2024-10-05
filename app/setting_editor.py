import streamlit as st
from streamlit_antd_components import tree, TreeItem
import os
import pandas as pd
import json

# カスタムCSSを使用して全体の幅を広げる
st.markdown(
    """
    <style>
    .block-container {
        width: 100% !important;           /* 画面幅の100%に設定 */
        max-width: 2000px !important;     /* 最大幅を2000pxに制限 */
        padding-left: 5%;
        padding-right: 5%;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# paramsのルートパスを定義
root_path = "params/"

# 無視したいフォルダ名のリスト
ignored_folders = ["__pycache__", ".DS_Store", "T_calib"]

# フルパスを保持するための辞書
path_map = {}

# ディレクトリ構造を再帰的に取得する関数
def get_directory_structure(rootdir, parent_path=""):
    structure = []
    current_path = os.path.join(parent_path, os.path.basename(rootdir))

    def traverse_directory(dirpath, parent_path):
        sub_items = []
        try:
            with os.scandir(dirpath) as it:
                for entry in it:
                    # 無視リストにあるフォルダ名ならスキップ
                    if entry.name in ignored_folders:
                        continue

                    full_path = os.path.join(parent_path, entry.name)
                    path_map[entry.name] = full_path  # フルパスをマッピング

                    if entry.is_dir():
                        # フォルダの場合、再帰的に取得し、その結果を子に追加
                        sub_items.append(
                            TreeItem(
                                entry.name,  # labelにファイル名またはフォルダ名を設定
                                children=traverse_directory(entry.path, full_path),
                                disabled=False
                            )
                        )
                    else:
                        # ファイルの場合、そのまま追加
                        sub_items.append(TreeItem(entry.name, disabled=False))
        except PermissionError:
            # アクセス拒否のフォルダがあった場合のエラーハンドリング
            pass
        return sub_items

    # ルートディレクトリのツリー構造を取得
    structure = traverse_directory(rootdir, rootdir)
    return structure

# ツリー構造を取得
directory_structure = get_directory_structure(root_path)

# 全体を選択できるようにparamsフォルダ全体をツリーの最初に追加
directory_structure = [TreeItem(label="params", children=directory_structure, disabled=False)]

# レイアウトを左右に分割
col1, col2 = st.columns([1, 1])  # 左:右 = 1:1のレイアウト

# 選択されたアイテムを一時的に保持するための変数
selected_items = []

# 左側のカラムにツリー構造を表示
with col1:
    new_selected_items = tree(
        items=directory_structure,
        label="ファイル・フォルダを選択してください",
        description="paramsディレクトリの内容を表示しています",
        width=500,
        height=600,
        open_all=True,
        checkbox=True,
        show_line=True,
        key="params_tree"
    )

# 選択されたアイテムを1つだけに制限する
if new_selected_items:
    # 常に最後に選択されたアイテムのみを保持
    selected_items = new_selected_items[-1:]  # 最後のアイテムだけを取り出す

# PONIファイルのフォーマット関数
def format_poni_content(content):
    formatted_content = ""
    for line in content.splitlines():
        if line.startswith("#"):  # コメント行はそのまま表示
            formatted_content += f"{line}\n"
        else:
            if ":" in line:
                key, value = line.split(":", 1)
                formatted_content += f"{key.strip()}: {value.strip()}\n"
            else:
                formatted_content += f"{line}\n"
    return formatted_content

# 右側のカラムに選択されたアイテムを表示
with col2:
    if selected_items:
        selected_item = selected_items[0]  # 最後のアイテムを取得
        selected_path = path_map.get(selected_item, "パスが見つかりません")  # フルパスを辞書から取得

        st.write("選択されたファイルのパス:")
        st.write(f"{selected_path}")

        # ファイルかフォルダかを判定
        if os.path.isfile(selected_path):
            file_extension = selected_path.split(".")[-1].lower()

            if file_extension == "csv":
                # CSVファイルを読み込んで表示
                try:
                    df = pd.read_csv(selected_path)
                    st.dataframe(df)
                except Exception as e:
                    st.write(f"CSVファイルの読み込みに失敗しました: {e}")

            elif file_extension == "json":
                # JSONファイルを読み込んでフォーマット表示
                try:
                    with open(selected_path, 'r') as f:
                        data = json.load(f)
                    st.json(data)
                except Exception as e:
                    st.write(f"JSONファイルの読み込みに失敗しました: {e}")

            elif file_extension in ["txt", "poni"]:
                # テキストファイルまたはPONIファイルとして表示
                try:
                    with open(selected_path, 'r') as f:
                        content = f.read()
                    if file_extension == "poni":
                        formatted_content = format_poni_content(content)
                        st.code(formatted_content, language="plaintext")
                    else:
                        st.code(content, language="plaintext")
                except Exception as e:
                    st.write(f"テキストファイルの読み込みに失敗しました: {e}")

            else:
                st.write("対応していないファイル形式です。")

        elif os.path.isdir(selected_path):
            st.write("フォルダが選択されています。")
        else:
            st.write("無効なアイテムが選択されました。")
    else:
        st.write("ファイルが選択されていません。")
