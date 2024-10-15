import os
import h5py
import numpy as np
import pandas as pd
from Common import Common
from filelock import FileLock

class HDF5(Common):
    SUPPORTED_FILE_TYPES = ['.hdf5', '.hdf', '.h5', '.nxs'] # 有効な拡張子を示すクラス変数

    def __init__(self, file_path):
        super().__init__()  # ログ用
        if any(file_path.endswith(ext) for ext in self.SUPPORTED_FILE_TYPES):
            self.file_path = file_path
        else:
            raise ValueError(
                f"ファイルパスが無効です。対応するHDFファイルでない可能性があります。\n\t有効なもの: {self.SUPPORTED_FILE_TYPES}"
            )

class HDF5Writer(HDF5):
    def __init__(self, file_path):
        super().__init__(file_path)
        if not os.path.exists(file_path):
            self._create_file()
        else:
            print(f"HDF5ファイルが見つかりました: {self.file_path}")

    def _create_file(self):
        with FileLock(f"{self.file_path}.lock"):
            with h5py.File(self.file_path, 'w') as f:
                f.create_group('entry')
        print(f"HDF5ファイルが作成されました: {self.file_path}")

    def write(self, *, data_path, data, compression=None, overwrite=False):
        with FileLock(f"{self.file_path}.lock"):
            if overwrite:
                self._delete_if_exists(data_path)
            else:
                if self._data_exists(data_path):
                    print(f"{data_path}にはすでにデータが存在します。上書きしたい場合は overwrite オプションをTrueにしてください。")
                    return

            self._write_data(data_path, data, compression)
            print(f"書き込みに成功しました: '{data_path}' in {self.file_path}")

    def _delete_if_exists(self, data_path):
        with h5py.File(self.file_path, 'a') as f:
            if data_path in f:
                del f[data_path]

    def _data_exists(self, data_path):
        with h5py.File(self.file_path, 'r') as f:
            return data_path in f

    def _write_data(self, data_path, data, compression):
        # 単一のnumpyのデータの扱いがめんどくさいので、一括で浮動小数点に変換する。
        if isinstance(data, (np.integer, np.floating)):
            data = float(data)
        if isinstance(data, (int, float, str, np.ndarray)):
            with h5py.File(self.file_path, 'a') as f:
                f.create_dataset(data_path, data=data, compression=compression)
        elif isinstance(data, pd.DataFrame):
            data.to_hdf(self.file_path, key=data_path, mode='a')
        else:
            raise TypeError(
                f"データの種類: {type(data)} は書き込めません。\n可能なもの: int, float, str, numpyの整数・小数系, np.ndarray, pd.DataFrame"
            )

    def delete(self, data_path):
        with FileLock(f"{self.file_path}.lock"):
            with h5py.File(self.file_path, 'a') as f:
                if data_path in f:
                    del f[data_path]
                    print(f"{data_path} を削除しました。")
                else:
                    raise KeyError(f"{data_path} が見つかりません。")

class HDF5Reader(HDF5):
    def __init__(self, file_path):
        super().__init__(file_path)
        print(f"HDF5ファイルが見つかりました: {self.file_path}")

    def read_data(self, data_path):
        with h5py.File(self.file_path, 'r') as f:
            if data_path in f:
                return f[data_path][:]
            else:
                raise KeyError(f"{data_path} が見つかりません。")

    def print_contents(self):
        with h5py.File(self.file_path, 'r') as f:
            def print_structure(name, obj):
                if isinstance(obj, h5py.Dataset):
                    # データセットの場合、shapeとdtypeを表示
                    print(f"\t -> Dataset: {name}, Shape: {obj.shape}, Type: {obj.dtype}")
                elif isinstance(obj, h5py.Group):
                    # グループの場合、グループ名のみを表示
                    print(f"Group: {name}")
            # HDF5ファイルの中身を再帰的に探索
            f.visititems(print_structure)
