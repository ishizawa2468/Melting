"""
状態方程式（Equation of State）を集約するメソッド集（クラスではないので注意）
"""

from pytheos.eqn_bm3 import *
from pytheos.eqn_vinet import *
from pytheos.eqn_therm import *

"""
それぞれの物質で実装している
"""
# B2-KCl
def calc_P_KCl_B2(V, T):
    # ref) Dewaele et al., 2012
    v0 = 54.5
    k0 = 17.2
    k0p = 5.89
    akt = 0.00224
    # 計算
    P_no_T = vinet_p(V, v0, k0, k0p) # 体積由来
    P_therm = T * akt # 温度由来
    P = P_no_T + P_therm # 合計
    return P

# cubic-diamond
def calc_P_c_diamond(self, V, T):
    pass