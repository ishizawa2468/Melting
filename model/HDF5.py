
from Common import Common
import os
import h5py
import numpy as np
import pandas as pd

class HDF5(Common):
    def __init__(self, file_path):
        super().__init__() # ログ用
        hdf_type = ['.hdf5', '.hdf', '.h5', '.nxs']
        for type in hdf_type: # ↑のリストにあれば設定する
            if file_path.endswith(type):
                self.file_path = file_path
        # ↑で設定されなければエラーを出す
        raise ValueError(f"ファイルパスが無効です。対応するHDFファイルでない可能性があります。\n\t有効なもの: {hdf_type}")


class HDF5Writer(HDF5):
    def __init__(self, *, file_path):
        super().__init__(file_path)
        if not os.path.exists(file_path):
            self._create_file()
        else:
            print("HDF5ファイルが見つかりました: " + self.file_path)

    def _create_file(self):
        with h5py.File(self.file_path, 'w') as f:
            f.create_group('entry')
        print("HDF5ファイルが作成されました: " + self.file_path)

    def write(self,
              compression=None, overwrite=False,
              *, data_path, data):
        mode = "a"

        if overwrite: # 上書きしたい場合は既存のデータを消してから
            with h5py.File(self.file_path, mode) as f:
                if data_path in f:
                    del f[data_path]
        else:
            with h5py.File(self.file_path, mode) as f:
                if data_path in f:
                    raise Exception(f"{data_path}にはすでにデータが存在します。上書きしたい場合は overwriteオプションをTrueにしてください。")

        # オブジェクトの種類によって分岐
        if isinstance(data, (int, float, str, np.ndarray)): # h5pyでそのまま書き込めるものの場合
            with h5py.File(self.file_path, mode) as f:
                f.create_dataset(data_path, data, compression=compression)
        elif isinstance(data, pd.DataFrame):
            # pandasのdfはそれ自体がhdf書き込みメソッドを持つ。indexも保存される。
            data.to_hdf(self.file_path, key=data_path, mode=mode) # 圧縮は指定してない。出来はするらしい: https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_hdf.html
        else:
            # NOTE pickleにすれば保存可能らしいが、hdf5には配列データ or スカラ値のみ保存する方針
            # dictはjsonなど、適切なものを使ったほうがいい気がする
            raise TypeError(f"データの種類: {type(data)} は書き込めません。\n可能なもの: int, float, str, np.ndarray, pd.DataFrame")
        print(f"Written successfully to '{data_path}' in {self.file_path}.")


class HDF5Reader(HDF5):
    def __init__(self, *, file_path):
        super().__init__(file_path)

    def get_data(self, data_path):
        # TODO 部分読み込みに対応
        with h5py.File(self.file_path, 'r') as f:
            # TODO pandasのDataFrameかどうかを判別するメソッド: https://chatgpt.com/c/66ff7c46-894c-8009-bd68-ff1330439ed9
            if data_path in f:
                return f[data_path][:]
            else:
                raise KeyError(f"'{data_path}' not found in {self.file_path}.")