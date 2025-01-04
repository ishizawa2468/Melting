import streamlit as st
import subprocess

# アプリのリスト (それぞれのStreamlitアプリのパスを指定)
apps = {
    "Run Selector": "app/apps/run_selector.py",
    "SPE Rotator": "app/spe_rotator/app.py",
    "HDF Viewer": "app/hdf_viewer/app.py",
    # "HDF Viewer_old": "app/apps/hdf_viewer.py",
    "Setting Editor": "app/apps/setting_editor.py",
    # "Another app": "path_to_app.py",
}

st.title("Streamlit App Manager")

# アプリ選択
# TODO セレクトボックスじゃなく、簡単な説明とそのアプリの起動ボタンを分けて表示する
selected_app = st.selectbox("Select an app to launch", list(apps.keys()))

if st.button("Launch App"):
    # 選択されたアプリを起動
    app_path = apps[selected_app]
    subprocess.Popen(["streamlit", "run", app_path])
    st.write(f"{selected_app} を起動しました")
