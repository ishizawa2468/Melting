import streamlit as st
import subprocess

# アプリのリスト (それぞれのStreamlitアプリのパスを指定)
apps = {
    "HDF viewer": "app/hdf_viewer.py",
    "Setting Editor": "app/setting_editor.py",
    # "Another app": "path_to_app.py",
}

st.title("Streamlit App Manager")

# アプリ選択
selected_app = st.selectbox("Select an app to launch", list(apps.keys()))

if st.button("Launch App"):
    # 選択されたアプリを起動
    app_path = apps[selected_app]
    subprocess.Popen(["streamlit", "run", app_path])
    st.write(f"{selected_app} を起動しました")
