"""
nxsとponiを読み込んで，cakingされたデータを読み出す
"""
import os
import numpy as np
import pandas as pd
from tqdm import tqdm

import h5py
from pyFAI.azimuthalIntegrator import AzimuthalIntegrator

from Setting import Setting
from HDF5 import HDF5Reader


class NxsFile(HDF5Reader):
    def __init__(self, nxs_path=None, poni_path=None, mask_path=None):
        super().__init__(file_path=nxs_path) # HDF5Readerの機能を持つ
        self.path_to_detector = "/entry/instrument/detector" # hdfとしてのデータまでのpath

        # nxsをもとに実行
        self._read_params()
        self._create_integrator() # AzimuthalIntegratorを作成する

        # 分割数の設定
        self.npt_rad = 5_000
        self.npt_azim = 5_000

        # poniとmaskの設定
        self._set_ref_path() # poniとmaskがあるref_dataへのpathを設定する

        if poni_path is None:
            poni_path = self._find_poni()
        self.set_poni(poni_path=poni_path)

        if mask_path is None:
            mask_path = self._find_mask()
        self.set_mask(mask_path=mask_path)


    def _read_params(self):
        with h5py.File(self.file_path, 'r') as f:
            self.exposure_ms = f.get(os.path.join(self.path_to_detector, 'count_time'))[0]
            self.filename = f.get(os.path.join(self.path_to_detector, 'collection/save_file_name'))[0].__str__()[2:-7]
        self.fps = 1_000.0 / self.exposure_ms

    def _create_integrator(self):
        ai = AzimuthalIntegrator()
        self.ai = ai

    def _set_ref_path(self):
        setting = Setting()
        self.ref_path = setting.PATH_TO_REF_DATA

    def _find_poni(self):
        pass

    def _find_mask(self):
        return os.path.join(self.ref_path, 'lambda_mask.npy')

    """maskファイルの設定"""
    def set_mask(self, *, mask_path=None):
        if mask_path.endswith('.npy'):
            self.ai.mask = np.load(mask_path) # AzimuthalIntegratorを作成した後でないとエラー
            print(f"Set mask: {mask_path}")
        else:
            raise Exception(f'Mask path {mask_path} not .npy')

    """poniファイルの設定"""
    def set_poni(self, *, poni_path=None):
        if poni_path is None:
            raise ValueError("poni_pathがNoneです")
        else:
            self.poni_path = poni_path
            print(f"Set poni: {self.poni_path}")
            self.ai.load(self.poni_path)

    def _read_all_img(self):
        with h5py.File(self.file_path, 'r') as f:
            self.dataset = f.get(os.path.join(self.path_to_detector, 'data'))[:]
            pass
    #     # 1frame目が飛んでいる時用の処理
    #     # 他で適用しても問題ないのでいつもやる
    #     if self.frame_num > 1:
    #         self.data[0,:,:] = self.data[1,:,:] * 1

    #     self.frame_num = self.data.shape[0]
    #     self.x_pixel = self.data.shape[1]
    #     self.y_pixel = self.data.shape[2]

    #     tmp_data = self.dataset[:] # NOTE dioptasのLambdaLoaderの読み込みと反転になっていたので、反転してる
    #     self.data = tmp_data[:, ::-1, :] # ここで反転。https://github.com/Dioptas/Dioptas/blob/5dff77dd0c4d3987f24c967a930b46166b069613/dioptas/model/loader/LambdaLoader.py

    def set_cake_data(self, npt_rad, npt_azim):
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

    def set_1d_pattern_data(self, npt_rad):
        I = []
        for i in tqdm(range(self.frame_num)):
            tth, I_1d = self.ai.integrate1d(self.data[i,:,:],
                                            npt=npt_rad,
                                            unit="2th_deg")
            I.append(I_1d)
        self.tth = np.array(tth)
        self.I = np.array(I)
