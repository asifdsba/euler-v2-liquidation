# Revision checks: matched Euler-Aave delay and repaid-value cutoffs. Run in the folder with the CSV files.
import pandas as pd,numpy as np,statsmodels.formula.api as smf
df=pd.read_csv("euler_liquidations.csv")
m=pd.read_csv("full_discount.csv");m=m[m.error.isna()].join(df,on="row",rsuffix="_d")
m=m[m["valuation.source"]=="historical-protocol-oracle"].copy()
db=pd.read_csv("delay_bins.csv")
for c in ["violator","vault","collateralAsset"]: pass
# Euler delay, repay summed as in notebook
m["day"]=m.timestamp.str[:10];K=["violator","vault","collateralAsset","day"]
rep=m.groupby(K).repayAssetsUsd.sum()
x=db.dropna(subset=["band"]).join(df,on="row",rsuffix="_d");x["day"]=x.timestamp.str[:10]
x["repay"]=[rep.get(k,np.nan) for k in x[K].itertuples(index=False,name=None)]
x["col"]=x.collateralAsset.str.lower();x["fast"]=x.band.isin(["same block","under 5 blocks","5-24 blocks"])
x["q"]=pd.to_datetime(x.day).dt.to_period("Q").astype(str)
bins=[0,100,1000,np.inf];L=["10-100","100-1k","1k+"]
x["size"]=pd.cut(x.repay,bins,labels=L,right=False)
print(pd.crosstab(x.fast,x["size"]),x.repay.isna().sum())
a=pd.read_csv("aave_priced.csv").drop_duplicates(["tx","log"])
ev=pd.read_csv("aave_events.csv",usecols=["block","tx","log","collateral"]).drop_duplicates(["tx","log"])
a=a.merge(ev[["tx","log","block"]],on=["tx","log"])
g=a.groupby("ep").agg(repay=("repay_usd","sum"),col=("collateral","first"),block=("block","min"))
g=g.join(pd.read_csv("aave_delay.csv").set_index("ep"),how="inner");g=g[g.repay>=10]
g["col"]=g.col.str.lower();g["fast"]=g.band.isin(["same block","under 5","5-24"])
g["size"]=pd.cut(g.repay,bins,labels=L,right=False)
# block->quarter via Euler block/time pairs
t=df.dropna(subset=["blockNumber","timestamp"]).sort_values("blockNumber")
ts=pd.to_datetime(t.timestamp,utc=True,format="mixed").astype("datetime64[s, UTC]").astype("int64")
g["q"]=pd.to_datetime(np.interp(g.block,t.blockNumber,ts),unit="s").to_period("Q").astype(str)
print(pd.crosstab(g.fast,g["size"]),len(g))
sym={}
for keys in (["col","size"],["col","size","q"]):
    e=x.groupby(keys,observed=True).fast.agg(["mean","size"]);h=g.groupby(keys,observed=True).fast.agg(["mean","size"])
    j=e.join(h,lsuffix="_e",rsuffix="_a",how="inner").dropna()
    j=j[(j.size_e>=(5 if len(keys)==2 else 1))&(j.size_a>=(5 if len(keys)==2 else 1))]
    print("==",keys,len(j))
    if len(keys)==2: print(j.round(3).to_string())
    for s,d in j.groupby(level="size",observed=True):
        print(s,len(d),int(d.size_e.sum()),int(d.size_a.sum()),round(np.average(d.mean_e,weights=d.size_e),3),round(np.average(d.mean_a,weights=d.size_e),3),(d.mean_a>d.mean_e).sum())
# cutoffs
usr=["0x1202f5c7b4b9e47a1a484e8b270be34dbbc75055","0x66a1e37c9b0eaddca17d3662d6c05f4decf3e110"]
def run(z,col,cut,label):
    z=z.copy();z["day"]=z.timestamp.str[:10];z["o"]=z.violator.str.lower().str[:40]
    e=z.groupby(["o","vault","collateralAsset","day"]).agg(r=("repayAssetsUsd","sum"),y=(col,"median")).reset_index()
    e=e[e.r>=cut];c=pd.cut(e.r,[0,100,1000,np.inf],right=False)
    f=smf.ols("y~np.log(r)",data=e).fit(cov_type="cluster",cov_kwds={"groups":pd.factorize(e.day)[0]})
    print(label,cut,len(e),e.groupby(c,observed=True).y.agg(["size","median"]).values.round(5).tolist(),f.params.iloc[1],f.bse.iloc[1],f.pvalues.iloc[1])
for c in (10,50): run(m,"discount",c,"disc")
y=df[(df.repayAssetsUsd>0)&(df.collateralAssetsUsd>0)&(df["valuation.source"]=="historical-protocol-oracle")].drop_duplicates(subset=[c for c in df.columns if c!="realized_bonus_ratio"])
y=y[~(y.collateralAsset.str.lower().isin(usr)&(y.timestamp>="2026-03-22"))]
for c in (0,1,10,50): run(y,"realized_bonus_ratio",c,"ratio")
