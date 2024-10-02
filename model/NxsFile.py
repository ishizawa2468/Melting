"""
nxsとponiを読み込んで，cakingされたデータを読み出す
"""
import os
import numpy as np
import pandas as pd
from tqdm import tqdm
import time

import h5py
from pyFAI.azimuthalIntegrator import AzimuthalIntegrator

from HDF5 import HDF5Reader


class NxsFile(HDF5Reader):
    def __init__(self, nxs_path=None, poni_path=None, mask_path=None):
        self.filepath = nxs_path
        print(f"Load Nexus: {self.filepath}")
        self.path_to_params = "/entry/instrument/detector"
        self._read_params() # 日付などを読み取る。poniを探すのに使う
        self._create_integrator() # AzimuthalIntegratorを作成する
        # poniの設定
        if poni_path is None:
            poni_path = self._find_poni()
        self.set_poni(poni_path=poni_path)
        # maskの設定
        if mask_path is None:
            mask_path = self._find_mask()
        self.set_mask(mask_path=mask_path)

    """maskファイルの設定"""
    def set_mask(self, *, mask_path=None):
        if mask_path.endswith('.npy'):
            self.mask = np.load(mask_path) # FIXME これだとaiには設定されてないんでは？
            print(f"Set mask: {mask_path}")
            print(f"\tMask shape: {self.mask.shape}")
        else:
            raise Exception(f'Mask path {mask_path} not .npy')

    """poniファイルの設定"""
    def set_poni(self, *, poni_path=None):
        if poni_path is None:
            raise ValueError("poni_pathがNoneです")
        else:
            self.poni_path = poni_path
            print(f"Set poni: {self.poni_path}")
            ai = AzimuthalIntegrator()
            ai.load(self.poni_path)
            self.ai = ai

    def _read_params(self):
        with h5py.File(self.filepath, 'r') as f:
            self.exposure_time = f.get(os.path.join(self.path_to_params, 'count_time'))

    def get_data(self, rotation=False): # これあとで消す
        print("データを読み込み中...")
        t1 = time.time()

        self.dataset = self.data_file.get('/entry/instrument/detector/data')
        tmp_data = self.dataset[:] # NOTE dioptasのLambdaLoaderの読み込みと反転になっていたので、反転してる
        self.data = tmp_data[:, ::-1, :] # ここで反転。https://github.com/Dioptas/Dioptas/blob/5dff77dd0c4d3987f24c967a930b46166b069613/dioptas/model/loader/LambdaLoader.py
        self.exposure_ms = self.data_file.get('/entry/instrument/detector/count_time')[0]
        self.framerate_sec = 1000.0 / self.exposure_ms
        self.filename = self.data_file.get('/entry/instrument/detector/collection/save_file_name')[0].__str__()[2:-7]
        del self.data_file
        del self.dataset

        self.frame_num = self.data.shape[0]
        self.x_pixel = self.data.shape[1]
        self.y_pixel = self.data.shape[2]
        # 1frame目が飛んでいる時用の処理
        # 他で適用しても問題ないのでいつもやる
        if self.frame_num > 1:
            self.data[0,:,:] = self.data[1,:,:] * 1

        t2 = time.time()
        print(f"完了 --- かかった時間{round(t2-t1)} s")

    def set_cake_data(self, npt_rad=1000, npt_azim=360):
        cake = []

        for i in tqdm(range(self.frame_num)):
            I, tth, azi = self.ai.integrate2d(self.data[i,:,:],
                                              npt_rad=npt_rad, # NOTE これはintegrate_1dと揃える
                                              npt_azim=npt_azim,
                                              unit="2th_deg")
            cake.append(I)

        self.cake = np.array(cake)
        self.tth = tth
        self.azi = azi
        del cake

    def set_1d_pattern_data(self, npt_rad=1000):
        I = []
        for i in tqdm(range(self.frame_num)):
            tth, I_1d = self.ai.integrate1d(self.data[i,:,:],
                                            npt=npt_rad,
                                            unit="2th_deg")
            I.append(I_1d)
        self.tth = np.array(tth)
        self.I = np.array(I)
