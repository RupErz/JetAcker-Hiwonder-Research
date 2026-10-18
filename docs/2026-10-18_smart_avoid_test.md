# Smart avoid vs original : 2026-10-18

## Setup
- Session 1: door, then box on right, then box on left
- Sessions 2–3: robot tilted at door (left side more open)
- Original (lidar_app, mode 1) run in same tilted spot — no log, observed + video

## Observations
- Smart: picks the more open side; loops at the door (0.5 s turn too short to escape)
- Original: always turns right after backing up, drifts right, backs into objects behind
- Both: back up with no rear sensing (front 90° slice only)
- Near-ties (e.g. 0.60 vs 0.61 m) make the choice basically noise; exact ties go RIGHT (else branch)

## Raw log
Each `set_running 1` → `set_running 0` is one session. Timestamps = seconds since boot (robot clock stuck at 1970).

```
> python3 ~/my_work/smart_avoid.py
/home/ubuntu/.local/lib/python3.10/site-packages/numpy/core/getlimits.py:549: UserWarning: The value of the smallest subnormal for <class 'numpy.float64'> type is zero.
  setattr(self, word, getattr(machar, word).flat[0])
/home/ubuntu/.local/lib/python3.10/site-packages/numpy/core/getlimits.py:89: UserWarning: The value of the smallest subnormal for <class 'numpy.float64'> type is zero.
  return self._float_to_str(self.smallest_subnormal)
[INFO] [0000002373.890725632] [smart_avoid]: start
[INFO] [0000002386.517648704] [smart_avoid]: lidar enter
[INFO] [0000002467.655500128] [smart_avoid]: interfaces.srv.SetInt64_Request(data=1)
[INFO] [0000002467.656616576] [smart_avoid]: set_running 1
[INFO] [0000002468.762942304] [smart_avoid]: SMART: left=0.71 m, right=0.71 m -> RIGHT
[INFO] [0000002471.907066336] [smart_avoid]: SMART: left=0.60 m, right=0.61 m -> RIGHT
[INFO] [0000002473.639769472] [smart_avoid]: SMART: left=0.81 m, right=0.67 m -> LEFT
[INFO] [0000002477.078584352] [smart_avoid]: SMART: left=0.60 m, right=0.60 m -> RIGHT
[INFO] [0000002478.808558304] [smart_avoid]: SMART: left=0.79 m, right=0.68 m -> LEFT
[INFO] [0000002482.175887936] [smart_avoid]: SMART: left=0.61 m, right=0.60 m -> LEFT
[INFO] [0000002484.951152640] [smart_avoid]: SMART: left=0.59 m, right=0.59 m -> RIGHT
[INFO] [0000002486.680346016] [smart_avoid]: SMART: left=0.76 m, right=0.71 m -> LEFT
[INFO] [0000002489.974021056] [smart_avoid]: SMART: left=0.61 m, right=0.62 m -> RIGHT
[INFO] [0000002491.691148384] [smart_avoid]: SMART: left=0.76 m, right=0.77 m -> RIGHT
[INFO] [0000002495.145597984] [smart_avoid]: SMART: left=0.64 m, right=0.59 m -> LEFT
[INFO] [0000002496.875944704] [smart_avoid]: SMART: left=0.79 m, right=0.74 m -> LEFT
[INFO] [0000002500.326714688] [smart_avoid]: SMART: left=0.61 m, right=0.63 m -> RIGHT
[INFO] [0000002502.047241824] [smart_avoid]: SMART: left=0.77 m, right=0.77 m -> RIGHT
[INFO] [0000002505.498428672] [smart_avoid]: SMART: left=0.65 m, right=0.60 m -> LEFT
[INFO] [0000002507.215498304] [smart_avoid]: SMART: left=0.81 m, right=0.74 m -> LEFT
[INFO] [0000002510.669871456] [smart_avoid]: SMART: left=0.62 m, right=0.63 m -> RIGHT
[INFO] [0000002512.387930016] [smart_avoid]: SMART: left=0.78 m, right=0.78 m -> LEFT
[INFO] [0000002514.108787264] [smart_avoid]: SMART: left=0.90 m, right=0.78 m -> LEFT
[INFO] [0000002517.630471328] [smart_avoid]: SMART: left=0.73 m, right=0.57 m -> LEFT
[INFO] [0000002519.364063136] [smart_avoid]: SMART: left=0.53 m, right=0.76 m -> RIGHT
[INFO] [0000002522.728915648] [smart_avoid]: SMART: left=0.58 m, right=0.59 m -> RIGHT
[INFO] [0000002524.461546592] [smart_avoid]: SMART: left=0.58 m, right=0.77 m -> RIGHT
[INFO] [0000002527.912225344] [smart_avoid]: SMART: left=0.66 m, right=0.57 m -> LEFT
[INFO] [0000002529.633756224] [smart_avoid]: SMART: left=0.62 m, right=0.75 m -> RIGHT
[INFO] [0000002533.009975360] [smart_avoid]: SMART: left=0.56 m, right=0.58 m -> RIGHT
[INFO] [0000002534.726716736] [smart_avoid]: SMART: left=0.68 m, right=0.76 m -> RIGHT
[INFO] [0000002539.148406016] [smart_avoid]: SMART: left=0.52 m, right=0.58 m -> RIGHT
[INFO] [0000002540.882469312] [smart_avoid]: SMART: left=0.60 m, right=0.55 m -> LEFT
[INFO] [0000002542.602778944] [smart_avoid]: SMART: left=0.69 m, right=0.71 m -> RIGHT
[INFO] [0000002545.830090880] [smart_avoid]: SMART: left=0.63 m, right=0.47 m -> LEFT
[INFO] [0000002547.551276320] [smart_avoid]: SMART: left=0.77 m, right=0.76 m -> LEFT
[INFO] [0000002550.927773024] [smart_avoid]: SMART: left=0.58 m, right=0.58 m -> LEFT
[INFO] [0000002552.648635616] [smart_avoid]: SMART: left=0.77 m, right=0.79 m -> RIGHT
[INFO] [0000002557.144655520] [smart_avoid]: SMART: left=0.40 m, right=0.72 m -> RIGHT
[INFO] [0000002559.919412416] [smart_avoid]: SMART: left=0.54 m, right=0.60 m -> RIGHT
[INFO] [0000002561.637561152] [smart_avoid]: SMART: left=0.55 m, right=0.69 m -> RIGHT
[INFO] [0000002564.868039040] [smart_avoid]: SMART: left=0.53 m, right=0.61 m -> RIGHT
[INFO] [0000002566.588833920] [smart_avoid]: SMART: left=0.63 m, right=0.69 m -> RIGHT
[INFO] [0000002569.488905472] [smart_avoid]: interfaces.srv.SetInt64_Request(data=0)
[INFO] [0000002569.489683072] [smart_avoid]: set_running 0
[INFO] [0000002779.611024704] [smart_avoid]: interfaces.srv.SetInt64_Request(data=1)
[INFO] [0000002779.612146656] [smart_avoid]: set_running 1
[INFO] [0000002780.722160000] [smart_avoid]: SMART: left=0.71 m, right=0.68 m -> LEFT
[INFO] [0000002783.940802624] [smart_avoid]: SMART: left=0.61 m, right=0.55 m -> LEFT
[INFO] [0000002785.658698240] [smart_avoid]: SMART: left=0.77 m, right=0.73 m -> LEFT
[INFO] [0000002789.026013984] [smart_avoid]: SMART: left=0.61 m, right=0.59 m -> LEFT
[INFO] [0000002790.744311456] [smart_avoid]: SMART: left=0.77 m, right=0.77 m -> LEFT
[INFO] [0000002794.108817056] [smart_avoid]: SMART: left=0.61 m, right=0.62 m -> RIGHT
[INFO] [0000002795.829735232] [smart_avoid]: SMART: left=0.77 m, right=0.80 m -> RIGHT
[INFO] [0000002799.343286912] [smart_avoid]: SMART: left=0.65 m, right=0.58 m -> LEFT
[INFO] [0000002801.060784896] [smart_avoid]: SMART: left=0.80 m, right=0.76 m -> LEFT
[INFO] [0000002803.529147008] [smart_avoid]: SMART: left=0.77 m, right=0.74 m -> LEFT
[INFO] [0000002806.908842848] [smart_avoid]: SMART: left=0.60 m, right=0.60 m -> LEFT
[INFO] [0000002808.626467648] [smart_avoid]: SMART: left=0.78 m, right=0.78 m -> RIGHT
[INFO] [0000002812.139899776] [smart_avoid]: SMART: left=0.63 m, right=0.57 m -> LEFT
[INFO] [0000002813.857825696] [smart_avoid]: SMART: left=0.80 m, right=0.73 m -> LEFT
[INFO] [0000002817.297299712] [smart_avoid]: SMART: left=0.60 m, right=0.58 m -> LEFT
[INFO] [0000002819.017712960] [smart_avoid]: SMART: left=0.78 m, right=0.74 m -> LEFT
[INFO] [0000002822.382219168] [smart_avoid]: SMART: left=0.60 m, right=0.61 m -> RIGHT
[INFO] [0000002824.103497568] [smart_avoid]: SMART: left=0.79 m, right=0.79 m -> RIGHT
[INFO] [0000002827.624584352] [smart_avoid]: SMART: left=0.64 m, right=0.58 m -> LEFT
[INFO] [0000002829.346402176] [smart_avoid]: SMART: left=0.81 m, right=0.75 m -> LEFT
[INFO] [0000002832.785431616] [smart_avoid]: SMART: left=0.62 m, right=0.59 m -> LEFT
[INFO] [0000002834.502613376] [smart_avoid]: SMART: left=0.79 m, right=0.76 m -> LEFT
[INFO] [0000002837.870635232] [smart_avoid]: SMART: left=0.62 m, right=0.62 m -> RIGHT
[INFO] [0000002839.600758368] [smart_avoid]: SMART: left=0.79 m, right=0.80 m -> RIGHT
[INFO] [0000002843.188265312] [smart_avoid]: SMART: left=0.65 m, right=0.57 m -> LEFT
[INFO] [0000002844.906418656] [smart_avoid]: SMART: left=0.81 m, right=0.74 m -> LEFT
[INFO] [0000002845.405095296] [smart_avoid]: interfaces.srv.SetInt64_Request(data=0)
[INFO] [0000002845.406429312] [smart_avoid]: set_running 0
[INFO] [0000002914.492658720] [smart_avoid]: interfaces.srv.SetInt64_Request(data=1)
[INFO] [0000002914.493993568] [smart_avoid]: set_running 1
[INFO] [0000002915.712746080] [smart_avoid]: SMART: left=0.75 m, right=0.72 m -> LEFT
[INFO] [0000002919.001905984] [smart_avoid]: SMART: left=0.62 m, right=0.58 m -> LEFT
[INFO] [0000002920.723524064] [smart_avoid]: SMART: left=0.78 m, right=0.75 m -> LEFT
[INFO] [0000002924.088031808] [smart_avoid]: SMART: left=0.61 m, right=0.61 m -> LEFT
[INFO] [0000002925.808730880] [smart_avoid]: SMART: left=0.78 m, right=0.78 m -> RIGHT
[INFO] [0000002929.259932544] [smart_avoid]: SMART: left=0.64 m, right=0.59 m -> LEFT
[INFO] [0000002930.977726048] [smart_avoid]: SMART: left=0.81 m, right=0.76 m -> LEFT
[INFO] [0000002934.416660192] [smart_avoid]: SMART: left=0.61 m, right=0.60 m -> LEFT
[INFO] [0000002936.137519040] [smart_avoid]: SMART: left=0.79 m, right=0.77 m -> LEFT
[INFO] [0000002939.575404992] [smart_avoid]: SMART: left=0.61 m, right=0.63 m -> RIGHT
[INFO] [0000002940.457006464] [smart_avoid]: interfaces.srv.SetInt64_Request(data=0)
[INFO] [0000002940.457639584] [smart_avoid]: set_running 0
```