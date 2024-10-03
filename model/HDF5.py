
from Common import Common
import os
import h5py
import numpy as np
import pandas as pd

class HDF5(Common):
    def __init__(self, file_path):
        self.file_name = file_path

    def get_file_name(self):
        return self.file_name


class HDF5Writer(HDF5):
    def __init__(self, *, file_path):
        super().__init__(file_path)
        if not os.path.exists(file_path):
            self._create_file()
        else:
            print("HDF5ファイルが見つかりました: " + self.file_name)

    def _create_file(self):
        with h5py.File(self.file_name, 'w') as f:
            f.create_group('entry')
        print("HDF5ファイルが作成されました: " + self.file_name)

    def write(self,
              compression=None, overwrite=False,
              *, data_path, data):
        mode = "a"

        if overwrite: # 上書きしたい場合は既存のデータを消してから
            with h5py.File(self.file_name, mode) as f:
                if data_path in f:
                    del f[data_path]
        else:
            with h5py.File(self.file_name, mode) as f:
                if data_path in f:
                    raise Exception(f"{data_path}にはすでにデータが存在します。上書きしたい場合は overwriteオプションをTrueにしてください。")

        # オブジェクトの種類によって分岐
        if isinstance(data, (int, float, str, np.ndarray)): # h5pyでそのまま書き込めるものの場合
            with h5py.File(self.file_name, mode) as f:
                f.create_dataset(data_path, data, compression=compression)
        elif isinstance(data, pd.DataFrame): # pandasのdfはそれ自体がhdf書き込みメソッドを持つ
            data.to_hdf(self.file_name, key=data_path, mode=mode, compression=compression)
        else:
            # NOTE pickleにすれば保存可能らしいが、hdf5には配列データ or スカラ値のみ保存する方針
            # dictはjsonなど、適切なものを使ったほうがいい気がする
            raise TypeError(f"データの種類: {type(data)} は書き込めません。\n可能なもの: int, float, str, np.ndarray, pd.DataFrame")
        print(f"Written successfully to '{data_path}' in {self.file_name}.")


class HDF5Reader(HDF5):
    def __init__(self, *, file_path):
        super().__init__(file_path)

    def read(self, data_path):
        with h5py.File(self.file_name, 'r') as f:
            if data_path in f:
                return f[data_path][:]
            else:
                raise KeyError(f"'{data_path}' not found in {self.file_name}.")