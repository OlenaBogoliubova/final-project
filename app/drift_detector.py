import numpy as np, asyncio
from alibi_detect.cd import KSDrift

ref_data = np.load("model/ref_data.npy")
cd = KSDrift(ref_data, p_val=0.05)

async def check_drift(features):
    await asyncio.sleep(0)
    x = np.array(features).reshape(1, -1)
    result = cd.predict(x)
    if result["data"]["is_drift"]:
        print("🚨 Drift detected!")
        return "drift"
    return "no_drift"
