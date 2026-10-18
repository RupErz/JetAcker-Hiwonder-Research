# Smart avoid: turn duration 0.5 s vs 1.5 s : 2026-10-18 evening

## What changed
When both sides are blocked (< 0.6 m): back up 1 s (unchanged) → turn while driving forward for **X s** → check lidar again.
- 0.5 s = Hiwonder original turn duration
- 1.5 s = my change (v2)

Line: `self.timestamp = time.time() + X` inside the `last_act == 3` block.

## Setup
Robot in front of the door, tilted slightly so left is a bit more open. Start spot NOT marked — positions vary slightly between runs.

## Results

| # | Turn | Escaped? | Time | Source |
|---|------|----------|------|--------|
| 1 | 1.5 s | yes | ~80 s (~70 s wiggle, ~15 s turn away) | log A |
| 2 | 1.5 s | yes | ~135 s | log A |
| 3 | 1.5 s* | yes | ~20 s | log A |
| 4 | 1.5 s* | yes | ~25 s | log A |
| 5 | 0.5 s | **no** | stopped after > 3 min | observed (log not saved) |
| 6 | 0.5 s | **no** | long, stopped | observed (log not saved) |
| 7 | 1.5 s | yes | ~23 s | log B |

\* Runs 3–4 were meant to be 0.5 s but the program was never restarted after copying the file (no new `start` line; decision interval ~2.74 s, same as other 1.5 s runs). So they were really 1.5 s.

## What I think it means
- 1.5 s escaped in every run (5/5); 0.5 s got stuck in both proper runs (0/2).
- Escape time varies a lot (20–135 s) → depends on start position and luck.
- Ping-pong: on near-ties the choice alternates L/R/L/R and turns cancel out. Escape happens when one side wins several times in a row (snowball).
- Ackermann: turning = driving forward on an arc, so the robot creeps toward the obstacle while turning.
- Not proven: start spot not marked, few runs. Next: tape the start spot, alternate 0.5/1.5, 3 runs each, 3-min cap.
- Lesson: after `scp`, always Ctrl+C and restart, and check for the `start` line.

## Log A — runs 1–4 (one terminal session)
```
[INFO] [0000000165.127533632] [smart_avoid]: start
[INFO] [0000000220.191665248] [smart_avoid]: lidar enter
[INFO] [0000000248.561581984] [smart_avoid]: interfaces.srv.SetInt64_Request(data=1)
[INFO] [0000000248.562586240] [smart_avoid]: set_running 1
[INFO] [0000000249.638741568] [smart_avoid]: SMART: left=0.73 m, right=0.72 m -> LEFT
[INFO] [0000000252.365851072] [smart_avoid]: SMART: left=0.71 m, right=0.72 m -> RIGHT
[INFO] [0000000255.093224672] [smart_avoid]: SMART: left=0.73 m, right=0.70 m -> LEFT
[INFO] [0000000257.817443296] [smart_avoid]: SMART: left=0.71 m, right=0.70 m -> LEFT
[INFO] [0000000260.544920000] [smart_avoid]: SMART: left=0.70 m, right=0.71 m -> RIGHT
[INFO] [0000000263.272285088] [smart_avoid]: SMART: left=0.70 m, right=0.68 m -> LEFT
[INFO] [0000000265.999265856] [smart_avoid]: SMART: left=0.69 m, right=0.69 m -> LEFT
[INFO] [0000000268.724135936] [smart_avoid]: SMART: left=0.67 m, right=0.69 m -> RIGHT
[INFO] [0000000271.451417504] [smart_avoid]: SMART: left=0.69 m, right=0.68 m -> LEFT
[INFO] [0000000275.652657312] [smart_avoid]: SMART: left=0.57 m, right=0.60 m -> RIGHT
[INFO] [0000000278.379325152] [smart_avoid]: SMART: left=0.60 m, right=0.56 m -> LEFT
[INFO] [0000000281.104123744] [smart_avoid]: SMART: left=0.55 m, right=0.57 m -> RIGHT
[INFO] [0000000283.830981760] [smart_avoid]: SMART: left=0.58 m, right=0.54 m -> LEFT
[INFO] [0000000286.546429120] [smart_avoid]: SMART: left=0.55 m, right=0.54 m -> LEFT
[INFO] [0000000289.269944160] [smart_avoid]: SMART: left=0.54 m, right=0.55 m -> RIGHT
[INFO] [0000000291.984979776] [smart_avoid]: SMART: left=0.55 m, right=0.53 m -> LEFT
[INFO] [0000000294.712336640] [smart_avoid]: SMART: left=0.54 m, right=0.54 m -> RIGHT
[INFO] [0000000297.424267264] [smart_avoid]: SMART: left=0.55 m, right=0.51 m -> LEFT
[INFO] [0000000300.151921056] [smart_avoid]: SMART: left=0.54 m, right=0.53 m -> LEFT
[INFO] [0000000302.867402464] [smart_avoid]: SMART: left=0.53 m, right=0.55 m -> RIGHT
[INFO] [0000000305.595896096] [smart_avoid]: SMART: left=0.55 m, right=0.52 m -> LEFT
[INFO] [0000000308.308247616] [smart_avoid]: SMART: left=0.53 m, right=0.55 m -> RIGHT
[INFO] [0000000311.023927936] [smart_avoid]: SMART: left=0.56 m, right=0.52 m -> LEFT
[INFO] [0000000313.734471360] [smart_avoid]: SMART: left=0.54 m, right=0.57 m -> RIGHT
[INFO] [0000000316.463487968] [smart_avoid]: SMART: left=0.56 m, right=0.51 m -> LEFT
[INFO] [0000000319.179004160] [smart_avoid]: SMART: left=0.61 m, right=0.58 m -> LEFT
[INFO] [0000000321.890642816] [smart_avoid]: SMART: left=0.66 m, right=0.60 m -> LEFT
[INFO] [0000000324.607146784] [smart_avoid]: SMART: left=0.69 m, right=0.60 m -> LEFT
[INFO] [0000000327.322080800] [smart_avoid]: SMART: left=0.76 m, right=0.61 m -> LEFT
[INFO] [0000000330.035005152] [smart_avoid]: SMART: left=1.53 m, right=0.66 m -> LEFT
[INFO] [0000000332.750084064] [smart_avoid]: SMART: left=0.99 m, right=0.75 m -> LEFT
[INFO] [0000000341.899514080] [smart_avoid]: SMART: left=0.42 m, right=0.40 m -> LEFT
[INFO] [0000000344.614004352] [smart_avoid]: SMART: left=0.68 m, right=0.53 m -> LEFT
[INFO] [0000000347.326154208] [smart_avoid]: SMART: left=0.45 m, right=0.54 m -> RIGHT
[INFO] [0000000348.667765216] [smart_avoid]: interfaces.srv.SetInt64_Request(data=0)
[INFO] [0000000348.668412896] [smart_avoid]: set_running 0
[INFO] [0000000584.917389664] [smart_avoid]: interfaces.srv.SetInt64_Request(data=1)
[INFO] [0000000584.918100352] [smart_avoid]: set_running 1
[INFO] [0000000586.172432416] [smart_avoid]: SMART: left=0.70 m, right=0.67 m -> LEFT
[INFO] [0000000588.923658752] [smart_avoid]: SMART: left=0.80 m, right=0.70 m -> LEFT
[INFO] [0000000591.687164160] [smart_avoid]: SMART: left=0.80 m, right=0.72 m -> LEFT
[INFO] [0000000595.447487072] [smart_avoid]: SMART: left=0.61 m, right=0.64 m -> RIGHT
[INFO] [0000000598.210307232] [smart_avoid]: SMART: left=0.78 m, right=0.74 m -> LEFT
[INFO] [0000000600.961436032] [smart_avoid]: SMART: left=0.78 m, right=0.79 m -> RIGHT
[INFO] [0000000603.724157376] [smart_avoid]: SMART: left=0.81 m, right=0.76 m -> LEFT
[INFO] [0000000607.556607360] [smart_avoid]: SMART: left=0.60 m, right=0.66 m -> RIGHT
[INFO] [0000000610.307324544] [smart_avoid]: SMART: left=0.63 m, right=0.66 m -> RIGHT
[INFO] [0000000613.070743872] [smart_avoid]: SMART: left=0.69 m, right=0.66 m -> LEFT
[INFO] [0000000615.821617408] [smart_avoid]: SMART: left=0.67 m, right=0.69 m -> RIGHT
[INFO] [0000000619.040068832] [smart_avoid]: SMART: left=0.75 m, right=0.75 m -> RIGHT
[INFO] [0000000621.791155904] [smart_avoid]: SMART: left=0.78 m, right=0.76 m -> LEFT
[INFO] [0000000624.554298720] [smart_avoid]: SMART: left=0.78 m, right=0.78 m -> LEFT
[INFO] [0000000628.374228928] [smart_avoid]: SMART: left=0.59 m, right=0.63 m -> RIGHT
[INFO] [0000000631.137743680] [smart_avoid]: SMART: left=0.66 m, right=0.64 m -> LEFT
[INFO] [0000000633.888487264] [smart_avoid]: SMART: left=0.62 m, right=0.66 m -> RIGHT
[INFO] [0000000636.640349600] [smart_avoid]: SMART: left=0.68 m, right=0.66 m -> LEFT
[INFO] [0000000639.401374784] [smart_avoid]: SMART: left=0.65 m, right=0.68 m -> RIGHT
[INFO] [0000000642.153840096] [smart_avoid]: SMART: left=0.71 m, right=0.69 m -> LEFT
[INFO] [0000000644.904885344] [smart_avoid]: SMART: left=0.69 m, right=0.72 m -> RIGHT
[INFO] [0000000647.656670176] [smart_avoid]: SMART: left=0.74 m, right=0.71 m -> LEFT
[INFO] [0000000650.419436160] [smart_avoid]: SMART: left=0.72 m, right=0.74 m -> RIGHT
[INFO] [0000000653.170852512] [smart_avoid]: SMART: left=0.77 m, right=0.74 m -> LEFT
[INFO] [0000000655.921155200] [smart_avoid]: SMART: left=0.76 m, right=0.77 m -> RIGHT
[INFO] [0000000658.672478656] [smart_avoid]: SMART: left=0.80 m, right=0.78 m -> LEFT
[INFO] [0000000661.435866688] [smart_avoid]: SMART: left=0.79 m, right=0.79 m -> RIGHT
[INFO] [0000000664.186738496] [smart_avoid]: SMART: left=0.81 m, right=0.69 m -> LEFT
[INFO] [0000000666.938123424] [smart_avoid]: SMART: left=0.82 m, right=0.81 m -> LEFT
[INFO] [0000000670.769959136] [smart_avoid]: SMART: left=0.62 m, right=0.66 m -> RIGHT
[INFO] [0000000673.520932448] [smart_avoid]: SMART: left=0.69 m, right=0.67 m -> LEFT
[INFO] [0000000676.272015904] [smart_avoid]: SMART: left=0.65 m, right=0.69 m -> RIGHT
[INFO] [0000000679.023150080] [smart_avoid]: SMART: left=0.71 m, right=0.69 m -> LEFT
[INFO] [0000000681.786149440] [smart_avoid]: SMART: left=0.69 m, right=0.72 m -> RIGHT
[INFO] [0000000684.537726656] [smart_avoid]: SMART: left=0.74 m, right=0.72 m -> LEFT
[INFO] [0000000687.288462432] [smart_avoid]: SMART: left=0.73 m, right=0.75 m -> RIGHT
[INFO] [0000000690.039704320] [smart_avoid]: SMART: left=0.78 m, right=0.76 m -> LEFT
[INFO] [0000000692.791062144] [smart_avoid]: SMART: left=0.77 m, right=0.78 m -> RIGHT
[INFO] [0000000695.529853600] [smart_avoid]: SMART: left=0.82 m, right=0.78 m -> LEFT
[INFO] [0000000698.281406656] [smart_avoid]: SMART: left=0.81 m, right=0.81 m -> RIGHT
[INFO] [0000000701.032277024] [smart_avoid]: SMART: left=0.84 m, right=0.71 m -> LEFT
[INFO] [0000000705.614726848] [smart_avoid]: SMART: left=0.67 m, right=0.59 m -> LEFT
[INFO] [0000000708.377786720] [smart_avoid]: SMART: left=0.68 m, right=0.62 m -> LEFT
[INFO] [0000000711.116491296] [smart_avoid]: SMART: left=0.70 m, right=0.66 m -> LEFT
[INFO] [0000000713.867811232] [smart_avoid]: SMART: left=0.74 m, right=0.70 m -> LEFT
[INFO] [0000000716.618900640] [smart_avoid]: SMART: left=0.78 m, right=0.72 m -> LEFT
[INFO] [0000000719.370021472] [smart_avoid]: SMART: left=0.84 m, right=0.76 m -> LEFT
[INFO] [0000000729.761300352] [smart_avoid]: SMART: left=0.61 m, right=0.44 m -> LEFT
[INFO] [0000000732.511512672] [smart_avoid]: SMART: left=0.71 m, right=0.63 m -> LEFT
[INFO] [0000000732.681885280] [smart_avoid]: interfaces.srv.SetInt64_Request(data=0)
[INFO] [0000000732.682555264] [smart_avoid]: set_running 0
[INFO] [0000000819.678628928] [smart_avoid]: lidar enter
[INFO] [0000000852.548082016] [smart_avoid]: interfaces.srv.SetInt64_Request(data=1)
[INFO] [0000000852.548764992] [smart_avoid]: set_running 1
[INFO] [0000000853.634056448] [smart_avoid]: SMART: left=0.70 m, right=0.66 m -> LEFT
[INFO] [0000000856.371969664] [smart_avoid]: SMART: left=0.79 m, right=0.69 m -> LEFT
[INFO] [0000000859.111861344] [smart_avoid]: SMART: left=0.76 m, right=0.67 m -> LEFT
[INFO] [0000000861.851084480] [smart_avoid]: SMART: left=0.76 m, right=0.73 m -> LEFT
[INFO] [0000000864.602116288] [smart_avoid]: SMART: left=0.81 m, right=0.79 m -> LEFT
[INFO] [0000000867.340394496] [smart_avoid]: SMART: left=0.90 m, right=0.81 m -> LEFT
[INFO] [0000000879.045910016] [smart_avoid]: SMART: left=0.67 m, right=0.44 m -> LEFT
[INFO] [0000000881.784857024] [smart_avoid]: SMART: left=0.77 m, right=0.70 m -> LEFT
[INFO] [0000000884.524280608] [smart_avoid]: SMART: left=0.68 m, right=0.73 m -> RIGHT
[INFO] [0000000884.602234368] [smart_avoid]: interfaces.srv.SetInt64_Request(data=0)
[INFO] [0000000884.603062464] [smart_avoid]: set_running 0
[INFO] [0000000924.512193152] [smart_avoid]: interfaces.srv.SetInt64_Request(data=1)
[INFO] [0000000924.513431968] [smart_avoid]: set_running 1
[INFO] [0000000925.801903776] [smart_avoid]: SMART: left=0.70 m, right=0.67 m -> LEFT
[INFO] [0000000928.529232960] [smart_avoid]: SMART: left=0.78 m, right=0.70 m -> LEFT
[INFO] [0000000931.264818016] [smart_avoid]: SMART: left=0.79 m, right=0.72 m -> LEFT
[INFO] [0000000934.004804768] [smart_avoid]: SMART: left=0.79 m, right=0.78 m -> LEFT
[INFO] [0000000936.750134912] [smart_avoid]: SMART: left=0.82 m, right=0.81 m -> LEFT
[INFO] [0000000939.471489408] [smart_avoid]: SMART: left=0.87 m, right=0.82 m -> LEFT
[INFO] [0000000942.210570112] [smart_avoid]: SMART: left=0.88 m, right=0.81 m -> LEFT
[INFO] [0000000949.273187072] [smart_avoid]: SMART: left=0.91 m, right=0.59 m -> LEFT
[INFO] [0000000952.012247680] [smart_avoid]: SMART: left=1.05 m, right=0.72 m -> LEFT
[INFO] [0000000958.305681088] [smart_avoid]: interfaces.srv.SetInt64_Request(data=0)
[INFO] [0000000958.306824864] [smart_avoid]: set_running 0
```

## Log B — run 7
```
[INFO] [0000001560.087903584] [smart_avoid]: start
[INFO] [0000001566.580833248] [smart_avoid]: lidar enter
[INFO] [0000001584.761731360] [smart_avoid]: interfaces.srv.SetInt64_Request(data=1)
[INFO] [0000001584.762393664] [smart_avoid]: set_running 1
[INFO] [0000001585.839314624] [smart_avoid]: SMART: left=0.60 m, right=0.59 m -> LEFT
[INFO] [0000001588.618262240] [smart_avoid]: SMART: left=0.68 m, right=0.61 m -> LEFT
[INFO] [0000001591.392747072] [smart_avoid]: SMART: left=0.74 m, right=0.63 m -> LEFT
[INFO] [0000001594.155891040] [smart_avoid]: SMART: left=0.75 m, right=0.67 m -> LEFT
[INFO] [0000001596.859274304] [smart_avoid]: SMART: left=0.75 m, right=0.75 m -> RIGHT
[INFO] [0000001599.634391584] [smart_avoid]: SMART: left=0.78 m, right=0.66 m -> LEFT
[INFO] [0000001602.409287104] [smart_avoid]: SMART: left=0.76 m, right=0.74 m -> LEFT
[INFO] [0000001605.184353664] [smart_avoid]: SMART: left=0.83 m, right=0.77 m -> LEFT
[INFO] [0000001607.961402464] [smart_avoid]: SMART: left=0.86 m, right=0.78 m -> LEFT
[INFO] [0000001618.239603104] [smart_avoid]: SMART: left=0.65 m, right=0.40 m -> LEFT
[INFO] [0000001620.503577696] [smart_avoid]: interfaces.srv.SetInt64_Request(data=0)
[INFO] [0000001620.504186528] [smart_avoid]: set_running 0
```