import xdanger as xd
xd.configure(lake="lake", impect="data/impect")
out = xd.score("Eredivisie 2026-2027", "impect", refresh=True)
for k, v in out.items(): print(k, getattr(v, "shape", v))
