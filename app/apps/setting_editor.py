import streamlit as st
from streamlit_antd_components import tree, TreeItem
import os
import pandas as pd
import json
import openpyxl
import shutil  # バックアップ用
import tempfile  # 一時ファイル用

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
    
    h1, h3 {
        padding-top: 0 !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# Title
st.markdown(
    """
    # Welcome to Setting Editor!
    """
)
# Navigation
col_Aim, col_Note = st.columns([1, 1])  # 左:右 = 1:1のレイアウト
with col_Aim:
    st.markdown(
        """
        ### 【目的】
        - 設定ファイルを閲覧しやすくする
        - プログラムで参照される ***.json, .csv, .txt*** をこの1つのGUIで編集できるようにする。
            - ついでにponiなどのtxtとして開けるものの中身も見られます。
        """
    )
with col_Note:
    st.markdown(
        """
        ### ⚠️ NOTE
        - 複数選んでも、基本的に最後に選択したものが表示され、編集できます。
        - ファイルは基本的に**目的の1つだけを選択**した状態で編集することを推奨します。
            - たくさん選ぶと、バグで意図したファイルが表示されないことがあります。
        """
    )

st.divider()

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
        except PermissionError as e:
            # アクセス拒否のフォルダがあった場合のエラーハンドリング
            print(e)
        return sub_items

    # ルートディレクトリのツリー構造を取得
    structure = traverse_directory(rootdir, rootdir)
    return structure

# ツリー構造を取得
directory_structure = get_directory_structure(root_path)

# 全体を選択できるようにparamsフォルダ全体をツリーの最初に追加
directory_structure = [TreeItem(label="params", children=directory_structure, disabled=False)]

# レイアウトを3分割
col1, col2, col3 = st.columns([1, 1, 1])  # 左:中央:右 = 1:1:1のレイアウト

# 選択されたアイテムを一時的に保持するための変数
selected_items = []

# 左側のカラムにツリー構造を表示
with col1:
    st.markdown( # TODO せっかくmarkdownで書くのでかっこよくする
        """
        ### 🌲 設定ファイルツリー
        """
    )
    new_selected_items = tree(
        items=directory_structure,
        width=500,
        height=500,
        open_all=True,
        checkbox=True,
        show_line=True,
        key="params_tree"
    )

# 選択されたアイテムを1つだけに制限する
if new_selected_items:
    # 常に最後に選択されたアイテムのみを保持
    selected_items = new_selected_items[-1:]  # 最後のアイテムだけを取り出す

    # フォルダが選択された場合の処理
    selected_item = selected_items[0]
    selected_path = path_map.get(selected_item, "パスが見つかりません")

    if os.path.isdir(selected_path):
        # フォルダ内のファイルを取得
        folder_contents = os.listdir(selected_path)
        # JSONファイルが1つだけ存在する場合は自動的にそれを選択
        json_files = [f for f in folder_contents if f.endswith(".json")]
        if len(json_files) == 1:
            selected_items = [json_files[0]]
            selected_path = os.path.join(selected_path, json_files[0])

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

# ファイルをトランザクション的に保存する関数
def transactional_save(original_path, new_content, save_func):
    backup_path = original_path + ".backup"
    try:
        # 元のファイルをバックアップ
        shutil.copyfile(original_path, backup_path)

        # 一時ファイルを使って保存
        temp_file = tempfile.NamedTemporaryFile(delete=False)
        with open(temp_file.name, 'w') as f:
            save_func(f, new_content)

        # 正常に保存できたら元のファイルを上書き
        shutil.move(temp_file.name, original_path)

        # バックアップを削除
        os.remove(backup_path)
        return True, None
    except Exception as e:
        # エラーが発生した場合、元のファイルに戻す
        if os.path.exists(backup_path):
            shutil.move(backup_path, original_path)
        return False, str(e)

# 中央のカラムと右側のカラムの内容を動的に更新するためのセッション状態
if 'file_content' not in st.session_state:
    st.session_state['file_content'] = None

if 'file_extension' not in st.session_state:
    st.session_state['file_extension'] = None

# 中央カラムに選択されたアイテムを表示
with col2:
    st.markdown(
        """
        ### 📂 ファイル表示
        """
    )
    if selected_items:
        st.write("選択されたファイルのパス:")
        st.write(f"{selected_path}")

        # ファイルかフォルダかを判定
        if os.path.isfile(selected_path):
            file_extension = selected_path.split(".")[-1].lower()
            st.session_state['file_extension'] = file_extension

            if file_extension == "csv":
                # CSVファイルを読み込んで表示
                try:
                    df = pd.read_csv(selected_path)
                    st.dataframe(df)
                    st.session_state['file_content'] = df
                except Exception as e:
                    st.write(f"CSVファイルの読み込みに失敗しました: {e}")

            elif file_extension == "json":
                # JSONファイルを読み込んでフォーマット表示
                try:
                    with open(selected_path, 'r') as f:
                        data = json.load(f)
                    st.json(data)
                    st.session_state['file_content'] = data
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
                        st.session_state['file_content'] = formatted_content
                    else:
                        st.code(content, language="plaintext")
                        st.session_state['file_content'] = content
                except Exception as e:
                    st.write(f"テキストファイルの読み込みに失敗しました: {e}")

            elif file_extension == "xlsx":
                try:
                    workbook = openpyxl.load_workbook(selected_path)
                    sheet = workbook.active
                    data = pd.DataFrame(sheet.values)  # Pandas DataFrameに変換
                    st.dataframe(data)
                    st.session_state['file_content'] = data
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

# 右側のカラムに編集機能を表示
with col3:
    st.markdown(
        """
        ### ✍️ 編集
        """
    )
    if selected_items and st.session_state['file_content'] is not None:
        selected_item = selected_items[0]
        selected_path = path_map.get(selected_item, "")
        file_extension = st.session_state['file_extension']

        if os.path.isfile(selected_path):
            if file_extension in ["csv", "json", "txt"]:
                if file_extension == "csv":
                    df = st.session_state['file_content']
                    edited_df = st.data_editor(df)  # experimental_data_editor から data_editor に変更
                    if st.button("保存"):
                        # トランザクション的に保存
                        success, error = transactional_save(
                            selected_path,
                            edited_df,
                            lambda f, content: content.to_csv(f, index=False)
                        )
                        if success:
                            # 保存成功後に再読み込みして中央のカラムを更新
                            df = pd.read_csv(selected_path)
                            st.session_state['file_content'] = df
                            st.success("CSVファイルが保存されました。")
                        else:
                            st.error(f"保存に失敗しました: {error}")

                elif file_extension == "json":
                    data = st.session_state['file_content']
                    edited_json = st.text_area("↓書き換えて【保存】ボタンを押す", json.dumps(data, indent=4), height=300)
                    if st.button("保存"):
                        # トランザクション的に保存
                        success, error = transactional_save(
                            selected_path,
                            edited_json,
                            lambda f, content: json.dump(json.loads(content), f, indent=4)
                        )
                        if success:
                            # 保存成功後に再読み込みして中央のカラムを更新
                            with open(selected_path, 'r') as f:
                                data = json.load(f)
                            st.session_state['file_content'] = data
                            st.success("JSONファイルが保存されました。")
                        else:
                            st.error(f"保存に失敗しました: {error}")

                elif file_extension == "txt":
                    content = st.session_state['file_content']
                    edited_content = st.text_area("↓書き換えて【保存】ボタンを押す", content, height=200)
                    if st.button("保存"):
                        # トランザクション的に保存
                        success, error = transactional_save(
                            selected_path,
                            edited_content,
                            lambda f, content: f.write(content)
                        )
                        if success:
                            # 保存成功後に再読み込みして中央のカラムを更新
                            with open(selected_path, 'r') as f:
                                content = f.read()
                            st.session_state['file_content'] = content
                            st.success("テキストファイルが保存されました。")
                        else:
                            st.error(f"保存に失敗しました: {error}")
