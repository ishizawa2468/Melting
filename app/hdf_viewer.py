import streamlit as st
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
    st.success(f"File path set: {file_path}")
else:
    if file_path:
        st.error("The file path is invalid or the file does not exist.")

# ファイルパスがsession_stateにあればファイルを開く
if 'file_path' in st.session_state and os.path.isfile(st.session_state.file_path):
    with h5py.File(st.session_state.file_path, 'r') as f:
        # 左右のカラムを作成
        col1, col2 = st.columns(2)

        # 左カラムにファイル構造を表示
        with col1:
            st.write("### HDF5 File Structure")

            # グループとデータセットを再帰的に表示し、データセット名をボタンで選択できるように
            def display_hdf5_tree(h5obj, indent=0):
                if isinstance(h5obj, h5py.Group):
                    for key, val in h5obj.items():
                        st.write("\t" * indent + f"📂 {key}")
                        display_hdf5_tree(val, indent + 4)
                elif isinstance(h5obj, h5py.Dataset):
                    if st.button(f"📝 {h5obj.name} (Dataset)", key=h5obj.name):
                        st.session_state.selected_dataset = h5obj.name

            display_hdf5_tree(f)

        # 右カラムに選択されたデータセットの内容を表示
        with col2:
            if 'selected_dataset' in st.session_state and st.session_state.selected_dataset in f:
                st.write(f"### Dataset Content: {st.session_state.selected_dataset}")
                data = f[st.session_state.selected_dataset][...]

                # 1次元データの場合プロット、2次元データの場合imshow
                if isinstance(data, np.ndarray):
                    if data.ndim == 0:
                        st.write(data)
                    elif data.ndim == 1:
                        # 1次元データの場合: プロット
                        fig, ax = plt.subplots()
                        ax.plot(data)
                        st.pyplot(fig)

                    elif data.ndim == 2:
                        # 2次元データの場合: imshowで表示
                        fig, ax = plt.subplots()
                        plt.imshow(data, cmap="jet")
                        plt.colorbar()
                        st.pyplot(fig)

                    else:
                        # それ以外のデータはそのまま表示
                        st.write(f"Array too large to display (shape: {data.shape})")
                else:
                    st.write(data)
