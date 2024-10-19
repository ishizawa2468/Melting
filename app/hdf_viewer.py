import streamlit as st
from streamlit_antd_components import tree, TreeItem
import h5py
import numpy as np
import matplotlib.pyplot as plt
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

# ファイルパスを入力するためのテキストボックス
file_path = st.text_input("Enter the path to an HDF5 file", "")

# ファイルパスが入力されたらsession_stateに保存
if file_path and os.path.isfile(file_path):
    st.session_state.file_path = file_path
    filename = file_path.split("/")[-1]
    location = file_path.replace(filename, "")
    st.markdown(
        f"### File set : {filename}\n"
        f"##### At : {location}"
    )
else:
    if file_path:
        st.error("The file path is invalid or the file does not exist.")

# フルパスを保持するための辞書
path_map = {}


# HDF5ファイルの構造を再帰的に取得する関数
def get_hdf5_structure(h5obj, parent_path=""):
    structure = []

    def traverse_hdf5(h5obj, parent_path):
        sub_items = []
        for key, val in h5obj.items():
            full_path = os.path.join(parent_path, key) if parent_path else key
            path_map[full_path] = full_path  # フルパスをマッピング

            if isinstance(val, h5py.Group):
                # グループ（フォルダ）の場合
                sub_items.append(
                    TreeItem(
                        label=full_path,  # フルパスをlabelに設定
                        children=traverse_hdf5(val, full_path),
                        disabled=False
                    )
                )
            elif isinstance(val, h5py.Dataset):
                # データセット（ファイル）の場合
                sub_items.append(TreeItem(label=full_path, disabled=False))  # フルパスをlabelに設定

        return sub_items

    structure = traverse_hdf5(h5obj, "")
    return structure


# HDF5ファイルのツリー構造を表示
if 'file_path' in st.session_state and os.path.isfile(st.session_state.file_path):
    with h5py.File(st.session_state.file_path, 'r') as f:
        # 左右のカラムを作成
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### 【HDF5ファイル構造】")
            hdf5_structure = get_hdf5_structure(f)
            tree_items = [TreeItem(label="Root", children=hdf5_structure, disabled=False)]

            selected_items = tree(
                items=tree_items,
                width=500,
                height=500,
                open_all=True,
                checkbox=False,
                show_line=True,
                key="hdf5_tree"
            )

            if selected_items:
                selected_item = selected_items  # 選択されたアイテム（データセットやグループ）

                # デバッグ用に表示して確認
                st.divider()
                st.write("↓デバッグ用表示")
                st.write(f"Selected item: {selected_item}")
                st.write(f"Available keys in path_map: {list(path_map.keys())}")

                # 正しいパスを取得
                if selected_item in path_map:
                    st.session_state.selected_dataset = path_map[selected_item]
                    st.write(f"Selected dataset path: {st.session_state.selected_dataset}")
                else:
                    st.error(f"Key '{selected_item}' not found in path_map.")

        with col2:
            if 'selected_dataset' in st.session_state:
                dataset_path = st.session_state.selected_dataset
                if dataset_path in f:
                    st.markdown(f"### Dataset Content: {dataset_path}")
                    data = f[dataset_path][...]

                    if isinstance(data, np.ndarray):
                        print(f"{data.ndim = }")
                        if data.ndim == 0:
                            st.write(f"{data}")
                        elif data.ndim == 1:
                            st.write(f"{data}")
                            fig, ax = plt.subplots()
                            ax.plot(data)
                            st.pyplot(fig)
                        elif data.ndim == 2:
                            fig, ax = plt.subplots()
                            plt.imshow(data, cmap="jet")
                            plt.colorbar()
                            st.pyplot(fig)
                        else:
                            st.write(f"Array too large to display (shape: {data.shape})")
                    else:
                        st.write(data)
                else:
                    st.error(f"The selected dataset '{dataset_path}' does not exist in the file.")
            else:
                st.markdown("### No dataset selected.")
