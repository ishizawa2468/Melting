import streamlit as st
from streamlit_antd_components import tree, TreeItem
import os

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

# ディレクトリ構造を再帰的に取得する関数
def get_directory_structure(rootdir):
    structure = []

    def traverse_directory(dirpath):
        sub_items = []
        try:
            with os.scandir(dirpath) as it:
                for entry in it:
                    if entry.is_dir():
                        # フォルダの場合、再帰的に取得し、その結果を子に追加
                        sub_items.append(
                            TreeItem(entry.name, children=traverse_directory(entry.path), disabled=False)
                        )
                    else:
                        # ファイルの場合、そのまま追加
                        sub_items.append(TreeItem(entry.name, disabled=False))
        except PermissionError:
            # アクセス拒否のフォルダがあった場合のエラーハンドリング
            pass
        return sub_items

    # ルートディレクトリのツリー構造を取得
    structure = traverse_directory(rootdir)
    return structure

# ツリー構造を取得
directory_structure = get_directory_structure(root_path)

# ツリー構造のウィジェットを作成
selected_items = tree(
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

# 選択されたアイテムを表示
if selected_items:
    st.write("選択されたアイテム: ", selected_items)
else:
    st.write("アイテムが選択されていません。")
