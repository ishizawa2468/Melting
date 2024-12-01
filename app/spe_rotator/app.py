import streamlit as st

import util

util.common_setting()

# 共通の表示
st.title("Welcome to SPE Rotator!")
st.markdown(
    """
    ### 【概要】
    - `.spe`ファイルを回転補正します。
    - 以下のようにページが分かれているので、←から選択してください。
        1. **(必須)** `.spe`があるフォルダを選ぶページ
        2. 回転角度を調べるページ
        3. 回転させるページ
    """
)

