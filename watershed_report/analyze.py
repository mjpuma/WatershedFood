from pathlib import Path
import hashlib,json, math, warnings
import pandas as pd,numpy as np,geopandas as gpd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
import networkx as nx
from scipy.stats import spearmanr
P=Path(__file__).resolve().parent; I=P/'inputs'; T=P/'tables'; F=P/'figures'; T.mkdir(exist_ok=True); F.mkdir(exist_ok=True)
read=lambda p:pd.read_csv(I/p)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
q=read('qcl_grain_production_2019_2021.csv'); assert sha(I/'qcl_grain_production_2019_2021.csv')==json.loads((I/'qcl_grain_manifest.json').read_text())['extract_sha256']; assert not q.duplicated(['Area Code','Item Code','Year']).any()
b=read('bridge/basin_country_crop_contributions.csv'); n=read('national/national_mapspam_production.csv'); f=read('faostat_mapspam_benchmark.csv'); trade=read('trade/basin_country_grain_trade_context.csv'); j=read('bridge/jurisdiction_inventory.csv'); s=read('atlas/basin_statistics.csv').set_index('basin'); c=read('overlay/intersection_crops.csv'); cl=read('national/national_closure.csv'); prod=read('overlay/production.csv'); crops=['wheat','maize','rice']; cs={'wheat':'#bd8033','maize':'#467db0','rice':'#24867d'}
assert json.loads((I/'national/manifest.json').read_text())['boundary_sha256']==json.loads((I/'overlay/boundary_manifest.json').read_text())['sha256']; assert len(n)==774 and not n.duplicated(['admin_code','crop']).any()
key=['intersection_id','crop']; a=b[(b.variable=='production')&b.crop.isin(crops)].copy(); assert len(a)==282
# Verify previous comparison numerators, independently recreate source denominators by audited FAO code.
assert np.allclose(a.merge(f,on=key,suffixes=('','_previous')).value,a.merge(f,on=key,suffixes=('','_previous')).value_previous)
a=a.merge(n[['admin_code','crop','national_mapspam_t','valid_cell_equivalents']].rename(columns={'valid_cell_equivalents':'national_valid_cells'}),on=['admin_code','crop'],how='left',validate='many_to_one')
a=a.merge(f[key+['fao_code','status']],on=key,validate='one_to_one').rename(columns={'status':'previous_fao_status'})
q.loc[q.Flag=='M','Value']=np.nan
q20=q[q.Year==2020].rename(columns={'Area Code':'fao_code','Value':'faostat_t','Flag':'faostat_flag','Area':'faostat_area'})
avg=q.groupby(['Area Code','crop']).Value.agg(['mean','count']).reset_index().rename(columns={'Area Code':'fao_code'}); avg['faostat_mean_t']=avg['mean'].where(avg['count']==3)
a=a.merge(q20[['fao_code','crop','faostat_t','faostat_flag','faostat_area']],on=['fao_code','crop'],how='left',validate='many_to_one').merge(avg[['fao_code','crop','faostat_mean_t']],on=['fao_code','crop'],how='left',validate='many_to_one')
a['spatial_share']=a.value/a.national_mapspam_t.where(a.national_mapspam_t>0);a['national_agreement_2020']=a.national_mapspam_t/a.faostat_t.where(a.faostat_t>0);a['national_agreement_mean']=a.national_mapspam_t/a.faostat_mean_t.where(a.faostat_mean_t>0);a['cross_source_2020']=a.value/a.faostat_t.where(a.faostat_t>0);a['cross_source_mean']=a.value/a.faostat_mean_t.where(a.faostat_mean_t>0)
assert np.allclose(a.cross_source_2020,f.set_index(key).loc[pd.MultiIndex.from_frame(a[key])].ratio_2020,equal_nan=True); assert (a.spatial_share.dropna()<=1+1e-6).all(); assert not ((a.value>0)&(a.national_mapspam_t==0)).any()
a['spatial_status']=np.select([a.is_residual,a.national_mapspam_t.isna(),a.national_mapspam_t.eq(0)],['residual','no geometry match','zero modeled denominator'],default='geometry matched')
# Irrigation and area per crop, same intersection and published crop quantity.
ir=c[(c.variable=='production')&(c.technology=='irrigated')][key+['value']].rename(columns={'value':'irrigated_t'});ha=c[(c.variable=='harvested_area')&(c.technology=='all')][key+['value']].rename(columns={'value':'harvested_ha'});a=a.merge(ir,on=key,validate='one_to_one').merge(ha,on=key,validate='one_to_one');a['irrigation_share']=a.irrigated_t/a.value.where(a.value>0); a['yield_t_ha']=a.value/a.harvested_ha.where(a.harvested_ha>0)
assert (a.irrigation_share.dropna()<=1+1e-6).all()
a=a.merge(trade[key+['join_iso3','network_import_weight','network_export_weight','matched_trade_node','network_import_to_total_weight_ratio']],on=key,validate='one_to_one')
edges={k:read(f'trade/{k}_mapped_bilateral_network.csv') for k in crops}; strengths=[]; partner=[]
for k,e in edges.items():
 e=e[(e.network_weight>0)&(e.exporter_iso3!=e.importer_iso3)].copy(); total=e.network_weight.sum(); x=e.groupby('exporter_iso3').network_weight.agg(['sum','size']).reset_index();x['crop']=k;x['global_export_weight_share']=x['sum']/total;x['export_partner_count']=x['size']; strengths.append(x.rename(columns={'exporter_iso3':'join_iso3'}));e['fraction']=e.network_weight/e.groupby('importer_iso3').network_weight.transform('sum');partner.append(e)
a=a.merge(pd.concat(strengths)[['join_iso3','crop','global_export_weight_share','export_partner_count']],on=['join_iso3','crop'],how='left',validate='many_to_one');a['export_overlap_index']=a.spatial_share*a.global_export_weight_share
# Primary substantive screen; show threshold sensitivity, no selection by outcome.
a['screen_100kt']=a.value.ge(100000)&a.spatial_share.notna()&a.iso3_clean.notna()&~a.is_residual
v=a[a.spatial_share.notna()&a.value.gt(0)&a.iso3_clean.notna()&~a.is_residual].copy(); h=a[a.screen_100kt].copy()
# National consistency: one row per geometry/crop, no duplication across basins.
ag=a.dropna(subset=['national_agreement_2020']).drop_duplicates(['admin_code','crop']).copy()
cl['residual_pct']=100*cl.residual_t/cl.global_t
bp=prod.pivot(index=['basin','crop'],columns=['variable','technology'],values='value');bp.columns=['_'.join(x) for x in bp.columns];bp=bp.reset_index();bp['irr_share']=bp.production_irrigated/bp.production_all.where(bp.production_all>0);bp['yield_t_ha']=bp.production_all/bp.harvested_area_all.where(bp.harvested_area_all>0)
bs=bp.groupby('basin')[['production_all','production_irrigated','harvested_area_all']].sum();s=s.join(bs[['production_irrigated']]);s['irrigation_mass_share']=s.production_irrigated/s.reported_production_t;s['jurisdictions']=j[~j.is_residual].groupby('basin').size();
# Grain mass share, count high concentration and production-weighted share (not a national total).
bg=h.groupby('basin').agg(high_share_rows=('spatial_share',lambda x:(x>=.5).sum()),screen_rows=('spatial_share','size'),screen_t=('value','sum')); s=s.join(bg).fillna({'high_share_rows':0,'screen_rows':0,'screen_t':0})
# Per-basin hypothetical uniform fractional loss, only conditional national exposure.
for shock in [.1,.25,.5]:a[f'national_loss_if_basin_{int(shock*100)}pct']=shock*a.spatial_share
# All-crop composition, top 8 global-in-pilot categories plus other.
area=bp.pivot(index='basin',columns='crop',values='harvested_area_all').fillna(0); top=area.sum().nlargest(8).index.tolist(); comp=area[top].div(area.sum(axis=1),axis=0);comp['other']=1-comp.sum(axis=1)
# Save analyses.
a.to_csv(T/'integrated_grain_rows.csv',index=False);s.to_csv(T/'basin_summary.csv');bp.to_csv(T/'basin_crop_metrics.csv',index=False);cl.to_csv(T/'national_closure.csv',index=False);ag.to_csv(T/'national_faostat_agreement.csv',index=False);h.sort_values('spatial_share',ascending=False).to_csv(T/'screened_concentrations.csv',index=False);h.sort_values('export_overlap_index',ascending=False).to_csv(T/'trade_overlap_screen.csv',index=False)
thresholds=pd.DataFrame([{'min_t':t,'rows':len(v[v.value>=t]),'share_ge_50pct':int((v.loc[v.value>=t,'spatial_share']>=.5).sum()),'share_ge_90pct':int((v.loc[v.value>=t,'spatial_share']>=.9).sum())} for t in [0,1000,10000,100000,1000000]]);thresholds.to_csv(T/'threshold_sensitivity.csv',index=False)
coverage=a.groupby(['crop','spatial_status']).size().unstack(fill_value=0);coverage.to_csv(T/'coverage.csv');
# Scenario candidates and concentration by basin / crop.
metrics=['reported_harvested_m2_per_resident','gamma','beta','population_millions','irrigation_mass_share','jurisdictions','high_share_rows'];corr=s[metrics].corr(method='spearman');corr.to_csv(T/'spearman_descriptive.csv');
summary={'rows':len(a),'spatial_defined':int(a.spatial_share.notna().sum()),'positive_defined':int((a.spatial_share.notna()&a.value.gt(0)).sum()),'spatial_gt_one':int((a.spatial_share>1+1e-6).sum()),'screen_rows':len(h),'screen_ge50':int((h.spatial_share>=.5).sum()),'screen_ge90':int((h.spatial_share>=.9).sum()),'distinct_screen_jurisdictions':int(h.admin_code.nunique()),'national_agreement_pairs':len(ag),'cross_2020_gt1':int((a.cross_source_2020>1+1e-6).sum()),'cross_mean_gt1':int((a.cross_source_mean>1+1e-6).sum()),'national_median_ratio':float(ag.national_agreement_2020.median()),'national_ratio_outside_20pct':int((~ag.national_agreement_2020.between(.8,1.2)).sum()),'screen_irrigated_ge50_and_share_ge50':int(((h.irrigation_share>=.5)&(h.spatial_share>=.5)).sum()),'population_total_selected':float(s.population_reported.sum())}
(T/'summary.json').write_text(json.dumps(summary,indent=2));print(summary);print('thresholds',thresholds.to_string(index=False));print('trade overlap',h.nlargest(15,'export_overlap_index')[['basin','country','crop','spatial_share','global_export_weight_share','export_overlap_index','irrigation_share']].to_string(index=False));print('irrigated',h[(h.irrigation_share>=.5)&(h.spatial_share>=.5)].sort_values('value',ascending=False)[['basin','country','crop','value','spatial_share','irrigation_share']].head(20).to_string(index=False));print('basin',s[['irrigation_mass_share','high_share_rows','screen_rows']].to_string());print('agreement',ag[['country','crop','national_agreement_2020','national_agreement_mean']].sort_values('national_agreement_2020',ascending=False).head(12).to_string(index=False))
# Figure factory
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#273747','xtick.color':'#273747','ytick.color':'#273747','axes.titleweight':'bold','figure.facecolor':'white','savefig.facecolor':'white','axes.grid':True,'grid.alpha':.17})
label=lambda x:str(x).replace('_',' ').title().replace('Ganges Brahmaputra','Ganges–Brahmaputra').replace('La Plata','La Plata')
figs=[]
def save(fig,title,caption):
 i=len(figs)+1; p=F/f'{i:02d}.png';fig.savefig(p,dpi=175,bbox_inches='tight',pad_inches=.18);fig.savefig(F/f'{i:02d}.pdf',bbox_inches='tight',pad_inches=.18);plt.close(fig);figs.append({'id':i,'title':title,'caption':caption,'file':p.name})
def figax(w=9,h=5.1):return plt.subplots(figsize=(w,h),layout='constrained')
def bar(series,title,unit,cap,color='#336c8b',log=False):
 fig,ax=figax();x=series.sort_values();ax.barh([label(k) for k in x.index],x,color=color);ax.set_xlabel(unit);ax.set_xscale('log' if log else 'linear');save(fig,title,cap)
def box(groups,title,xlabel,cap):
 fig,ax=figax(); names=list(groups);vals=[np.asarray(groups[k].dropna()) for k in names];ax.boxplot(vals,tick_labels=[label(k) for k in names],showfliers=False,patch_artist=True,boxprops={'facecolor':'#dbe7ed','edgecolor':'#336c8b'},medianprops={'color':'#204458'});rng=np.random.default_rng(41)
 for i,x in enumerate(vals,1):ax.scatter(i+rng.uniform(-.13,.13,len(x)),x,s=12,alpha=.5,color='#326a83');ax.set_ylabel(xlabel)
 save(fig,title,cap)
def ecdf(groups,title,xlab,cap):
 fig,ax=figax();
 for k,x in groups.items():
  x=np.sort(np.asarray(x.dropna()));
  if len(x):ax.step(x,np.arange(len(x),0,-1)/len(x),where='pre',label=f'{label(k)} (n={len(x)})',color=cs.get(k,None))
 ax.set(xlabel=xlab,ylabel='Empirical exceedance fraction',ylim=(0,1.03));ax.legend(fontsize=9);save(fig,title,cap)
world=gpd.read_file(I/'world_display.geojson'); geo=gpd.read_file(I/'overlay/intersections.geojson'); geo['basin']=geo.basin.astype(str);basgeo=geo.dissolve(by='basin');
def basinmap(vals,title,cap,cmap='viridis',log=False):
 fig,ax=figax(10,5.2);world.plot(ax=ax,color='#eef0ed',edgecolor='#c3c8c8',linewidth=.3);g=basgeo.join(vals.rename('metric'));g.plot(ax=ax,column='metric',legend=True,cmap=cmap,edgecolor='#354650',linewidth=.45,norm=LogNorm(vmin=vals[vals>0].min(),vmax=vals.max()) if log else None,legend_kwds={'shrink':.68});ax.set(xlim=(-180,180),ylim=(-60,80));ax.set_axis_off();save(fig,title,cap)
# 1-7 maps
fig,ax=figax(10,5.2);world.plot(ax=ax,color='#edf0ee',edgecolor='#c3c8c8',linewidth=.3);basgeo.reset_index().plot(ax=ax,column='basin',cmap='tab20',edgecolor='#354650',linewidth=.5); pts=basgeo.representative_point();
for k,p in pts.items():ax.annotate(label(k),(p.x,p.y),fontsize=7,xytext=(3,4),textcoords='offset points')
ax.set(xlim=(-180,180),ylim=(-60,80));ax.set_axis_off();save(fig,'The 12-basin pilot','Actual basin intersections dissolved to the original pilot footprint; contextual world outlines are simplified and are not used in calculations.')
basinmap(s.population_millions,'Population within selected watersheds','GHS-POP 2020 modeled population, millions; not observed census counts. Log color scale.','Blues',True)
basinmap(s.reported_harvested_m2_per_resident,'Harvested area per resident','All 46 categories, including nonfood crops; harvested area counts repeated harvests and is not agricultural land area or self-sufficiency. m²/person; log scale.','YlGn',True)
basinmap(s.gamma,'Crop diversity across watersheds','Effective number of harvested-area crop categories, Hill order two; 46-category inventory.','viridis')
basinmap(s.beta,'Between-jurisdiction crop differentiation','Beta = gamma/alpha. National partition dependence is intrinsic; values near one in single-jurisdiction basins are not evidence of spatial homogeneity.','magma')
basinmap(s.irrigation_mass_share*100,'Irrigated share of reported crop mass','Production-mass weighted across 46 crop categories; not water withdrawal, water scarcity or irrigation area. Percent.','YlGnBu')
basinmap(s.high_share_rows,'Concentrated staple production across the pilot','Number of grain–jurisdiction rows with ≥100 kt modeled basin output and ≥50% of national modeled production. Descriptive threshold, not vulnerability classification.','OrRd')
# 8-10 country choropleths, max of individual basin shares, avoid summing.
for k in crops:
 vals=v[v.crop==k].groupby('iso3_clean').spatial_share.max()*100; w=world.merge(vals.rename('share'),left_on='iso_a3',right_index=True,how='left');fig,ax=figax(10,5.2);w.plot(ax=ax,column='share',cmap='YlOrRd',vmin=0,vmax=100,legend=True,missing_kwds={'color':'#e6e9e7'},edgecolor='#a5afaf',linewidth=.35,legend_kwds={'shrink':.65});basgeo.boundary.plot(ax=ax,color='#365e78',linewidth=.4);ax.set(xlim=(-180,180),ylim=(-60,80));ax.set_axis_off();save(fig,f'{label(k)}: maximum single-basin national share','Percent of national modeled crop output in the most important sampled basin; gray = not mapped or no positive comparison. Simplified display geography; some ISO matches absent. No summing across basins.')
# 11-17 distribution / bars
bar(s.population_millions,'Population scale','Million modeled residents','GHS-POP counts; 2020 structural snapshot.')
bar(s.reported_harvested_m2_per_resident,'Productive-capacity contrast','Reported harvested m²/person','Log scale; not dietary capacity. Murray–Darling and Colorado illustrate a wide structural contrast.',log=True)
bar(s.gamma,'Effective crop diversity','Hill N2','Area-based pooled diversity; all 46 categories.')
bar(s.beta,'Differentiation among national jurisdictions','Hill beta','Partition-dependent differentiation; compare alongside jurisdiction counts.')
fig,ax=figax();comp.plot.barh(stacked=True,ax=ax,colormap='tab20',width=.82);ax.set_yticks(range(len(comp)),[label(k) for k in comp.index]);ax.set_xlabel('Fraction of reported harvested area');ax.legend(loc='upper center',bbox_to_anchor=(.5,-.12),ncol=4,fontsize=8);save(fig,'Crop composition across basins','Eight largest crop categories by total reported area across pilot (not global) and all other categories combined.')
box({k:v.loc[v.crop==k,'spatial_share']*100 for k in crops},'National dependence: all positive mapped rows','National modeled output share (%)','Rows are basin × jurisdiction × crop; box and points are descriptive, not independent statistical samples.')
box({k:h.loc[h.crop==k,'spatial_share']*100 for k in crops},'National dependence: substantive-output screen','National modeled output share (%)','≥100 kt basin production; mapped ISO candidate. Small fragments removed for this view only.')
box({k:h.loc[h.crop==k,'irrigation_share']*100 for k in crops},'Irrigation dependence by crop','Irrigated share of basin crop mass (%)','Same ≥100 kt screen; modeled irrigated production is not drought sensitivity.')
box({k:bp.loc[bp.crop==k,'yield_t_ha'] for k in crops},'Basin-scale crop yields','Reported tonnes/harvested hectare','Twelve basins; zero harvested area yields remain undefined.')
# exceedance 20-24
for group,ttl in [(v,'All positive mapped rows'),(h,'At least 100 kt of basin output')]:ecdf({k:group.loc[group.crop==k,'spatial_share']*100 for k in crops},f'Empirical exceedance: {ttl}','National modeled production share (%)','Unweighted row exceedance, not annual hazard probability. Observations share basins/countries and are not independent.')
ecdf({f'≥{t/1000:g} kt':v.loc[v.value>=t,'spatial_share']*100 for t in [1000,10000,100000,1000000]},'Dependence sensitivity to production scale','National modeled output share (%)','Shows how the empirical distribution changes with the minimum basin output; no inferential p-values.')
ecdf({k:h.loc[h.crop==k,'irrigation_share']*100 for k in crops},'Empirical exceedance of irrigation dependence','Irrigated share of production (%)','≥100 kt screen. No inference about irrigation-water source or hazard frequency.')
ecdf({f'{int(x*100)}% basin loss':h.spatial_share*100*x for x in [.1,.25,.5]},'Conditional exposure under uniform basin loss','Hypothetical national crop production loss (%)','Arithmetic scenarios only: L = basin share × imposed fractional loss. No event probabilities, adaptation, crop calendar or cascade modeled.')
# 25-29 validation
fig,ax=figax();
for k in crops:
 d=ag[(ag.crop==k)&(ag.national_mapspam_t>0)];ax.scatter(d.faostat_t,d.national_mapspam_t,label=label(k),s=24,alpha=.75,color=cs[k]);
lo=min(ag.loc[ag.national_mapspam_t>0,'faostat_t'].min(),ag.loc[ag.national_mapspam_t>0,'national_mapspam_t'].min());hi=max(ag.faostat_t.max(),ag.national_mapspam_t.max());ax.plot([lo,hi],[lo,hi],'--',color='#555');ax.set(xscale='log',yscale='log',xlabel='FAOSTAT 2020 national production (t)',ylabel='National MapSPAM production (t)');ax.legend();save(fig,'National production agreement','Unique geometry–crop pairs within the pilot that have positive FAOSTAT denominator and positive modeled production. Log axes; FAOSTAT may inform MapSPAM, so not independent validation.')
fig,ax=figax();
for k in crops:
 d=ag[(ag.crop==k)&(ag.national_agreement_2020>0)&(ag.national_agreement_mean>0)];ax.scatter(d.national_agreement_2020,d.national_agreement_mean,label=label(k),color=cs[k],alpha=.7,s=25)
ax.axvline(1,color='#888',ls='--');ax.axhline(1,color='#888',ls='--');ax.set(xscale='log',yscale='log',xlabel='National SPAM / FAOSTAT 2020',ylabel='National SPAM / FAOSTAT 2019–21 mean');ax.legend();save(fig,'Reference-period sensitivity of national agreement','Unique geometry–crop pairs with positive matched denominators in both periods. Temporal averaging can improve or worsen agreement.')
fig,ax=figax();d=a[(a.cross_source_2020>0)&a.spatial_share.notna()];
for k in crops:
 x=d[d.crop==k];ax.scatter(x.spatial_share*100,x.cross_source_2020*100,color=cs[k],label=label(k),alpha=.65,s=23)
ax.axhline(100,color='#a44',ls='--');ax.set(xlabel='Internal national MapSPAM share (%)',ylabel='Basin SPAM / national FAOSTAT (%)',yscale='log');ax.legend();save(fig,'Cross-source anomalies versus spatial shares','Cross-source ratios can exceed 100%; internal shares cannot except for tolerance. Positive ratios shown on log y axis.')
fig,ax=figax();ax.bar(cl.crop,cl.residual_pct,color=[cs[k] for k in cl.crop]);ax.set_ylabel('Unassigned global raster production (%)');save(fig,'Global national partition residual','Country assignment excludes offshore/coastal or unmatched raster fractions. Residual preserved; national sums match the geometry union within 0.01 tonne.')
fig,ax=figax();coverage.plot.bar(stacked=True,ax=ax,color=['#7397ad','#b8c8ca','#e2b57b','#a4a6a6']);ax.set_ylabel('Intersection rows');ax.legend(fontsize=8);save(fig,'National denominator coverage','All 282 rows, including unassigned territory and zero modeled denominators; geometry match is not proof of FAOSTAT territorial equivalence.')
# 30-35 networks + scatter
fig,ax=figax(10,6);d=h[h.spatial_share>=.5];G=nx.Graph();basins=sorted(d.basin.unique());countries=sorted(d.admin_code.unique());G.add_nodes_from(basins,bipartite=0);G.add_nodes_from(countries,bipartite=1)
for (bas,co),x in d.groupby(['basin','admin_code']):G.add_edge(bas,co,weight=len(x))
pos={k:(0,i/max(1,len(basins)-1)) for i,k in enumerate(basins)};pos.update({k:(1,i/max(1,len(countries)-1)) for i,k in enumerate(countries)})
nx.draw_networkx_edges(G,pos,ax=ax,alpha=.4,width=[G[u][w]['weight']*.8 for u,w in G.edges]);nx.draw_networkx_nodes(G,pos,nodelist=basins,node_color='#326a83',node_size=90,ax=ax);nx.draw_networkx_nodes(G,pos,nodelist=countries,node_color='#b98538',node_size=38,ax=ax)
for k in basins:ax.text(-.035,pos[k][1],label(k),ha='right',va='center',fontsize=8)
for k in countries:ax.text(1.035,pos[k][1],k,ha='left',va='center',fontsize=7)
ax.set(xlim=(-.45,1.25),ylim=(-.045,1.045));ax.axis('off');save(fig,'Basin–national production dependency network','Edge means at least one staple has ≥100 kt modeled basin output and ≥50% national share. Width is number of qualifying crops. Not trade flows.')
for k in crops:
 e=edges[k]; d=h[(h.crop==k)&(h.global_export_weight_share>0)].nlargest(6,'export_overlap_index').drop_duplicates('join_iso3');ex=d.join_iso3.tolist();e=e[(e.exporter_iso3.isin(ex))&(e.network_weight>0)];e=e.sort_values('network_weight',ascending=False).groupby('exporter_iso3').head(3);gg=nx.DiGraph();gg.add_edges_from(e[['exporter_iso3','importer_iso3']].itertuples(index=False,name=None));fig,ax=figax(9,5.6);pos=nx.spring_layout(gg,seed=27,k=1.3/math.sqrt(max(1,len(gg))));nodes=list(gg.nodes);nx.draw_networkx(gg,pos,ax=ax,node_size=[550 if x in ex else 230 for x in nodes],node_color=['#326a83' if x in ex else '#d8bb81' for x in nodes],font_size=7,arrowsize=10,edge_color='#83969e',width=.8,alpha=.9);ax.axis('off');save(fig,f'{label(k)}: selected trade-network connections','Top three positive outbound network-weight links for each selected exporter (up to six highest basin–export overlap rows, distinct nodes). Edges show national reference-network context only; no basin origin attribution.')
fig,ax=figax();
for k in crops:
 d=h[(h.crop==k)&h.global_export_weight_share.gt(0)];ax.scatter(d.spatial_share*100,d.global_export_weight_share*100,s=25+np.sqrt(d.value/100000)*6,alpha=.7,color=cs[k],label=label(k))
ax.set(yscale='log',xlabel='National crop output in basin (%)',ylabel='Share of global crop network export weight (%)');ax.legend();save(fig,'Production concentration meets exporter importance','Marker size scales with square root of basin output. Crop-specific network weights are unit-agnostic; ranks/relative shares do not establish physical trade volumes.')
fig,ax=figax();
for k in crops:
 d=h[h.crop==k];ax.scatter(d.spatial_share*100,d.irrigation_share*100,color=cs[k],label=label(k),alpha=.7,s=24+np.sqrt(d.value/100000)*5)
ax.axvline(50,ls='--',color='#888');ax.axhline(50,ls='--',color='#888');ax.set(xlabel='National modeled crop output in basin (%)',ylabel='Irrigated share of basin crop mass (%)');ax.legend();save(fig,'Joint production and irrigation concentration','≥100 kt output screen. Upper right indicates simultaneous concentration, not hydrological hazard or observed shortage.')
fig,ax=figax();im=ax.imshow(corr,cmap='RdBu_r',vmin=-1,vmax=1);labs=['Harvest area/person','Diversity gamma','Differentiation beta','Population','Irrigated mass share','Jurisdiction count','High-share rows'];ax.set_xticks(range(len(labs)),labs,rotation=45,ha='right');ax.set_yticks(range(len(labs)),labs)
for i in range(len(labs)):
 for k in range(len(labs)):ax.text(k,i,f'{corr.iloc[i,k]:.2f}',ha='center',va='center',fontsize=8,color='white' if abs(corr.iloc[i,k])>.65 else '#233')
fig.colorbar(im,ax=ax,shrink=.7);save(fig,'Exploratory rank relationships','Spearman correlations across 12 purposively selected basins; no hypothesis tests or causal interpretation. High-share count depends on partition and size.')
fig,ax=figax();ax.scatter(s.gamma,s.reported_harvested_m2_per_resident,c=s.irrigation_mass_share,cmap='viridis',s=55); 
for k,r in s.iterrows():ax.annotate(label(k),(r.gamma,r.reported_harvested_m2_per_resident),fontsize=7,xytext=(4,3),textcoords='offset points')
ax.set(yscale='log',xlabel='Crop diversity (Hill gamma)',ylabel='Reported harvested area per resident (m²)');save(fig,'Diversity and productive capacity','Twelve pilot basins; association is descriptive. Point color indicates irrigation mass share, not a risk category.')
# save figure inventory
(T/'figure_index.json').write_text(json.dumps(figs,indent=2)); print('figures',len(figs))
