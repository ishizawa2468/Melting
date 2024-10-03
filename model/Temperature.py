"""
温度に関するクラス
"""
import pandas as pd
from SpeReference import SpeReference

class TemperatureDist:
    def __init__(self, path: str):
        # csvでもspeでも読めるようにする
        if path.endswith('.csv'):
            self._read_from_csv(path)
        elif path.endswith('.spe'):
            self._read_from_spe(path)
        else:
            raise Exception("対応していないファイル拡張子です: " + path)

    def _read_from_csv(self, path):
        df = pd.read_csv(path)
        df.drop(['ROI','Frame','Wavelength'], axis=1, inplace=True)
        df = df.pivot(index='Row', columns='Column', values='Intensity')
        """
        colormapをある程度見やすくするために、例外的な値を置き換える
        1. 強度が12,000以上のところをに置き換える
        2. 強度がマイナスのところを0に置き換える
        """
        df[df >= 12000] = 0
        df[df < 0] = 0
        self.frame = df.shape[0]
        self.pixel = df.shape[1]
        self.df = df

    def _read_from_spe(self, path):
        dist_spe = SpeReference(path)
        # TODO setする